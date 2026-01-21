"""
FastAPI Backend for CarbonStream

Automated emission compliance reporting for IMO DCS / EU MRV.
"""

from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional
import os
from dotenv import load_dotenv

# Import core modules
import sys
sys.path.append('../src')
from emission_calculator import (
    MaritimeDocumentParser,
    EmissionCalculator,
    CIICalculator,
    ComplianceValidator,
    FuelConsumption,
    EmissionReport
)

load_dotenv()

app = FastAPI(
    title="CarbonStream API",
    description="Automated Maritime Emission Compliance System",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "https://*.vercel.app", os.getenv("FRONTEND_URL", "")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
parser = MaritimeDocumentParser()
emission_calc = EmissionCalculator()
cii_calc = CIICalculator()
validator = ComplianceValidator()


class VoyageData(BaseModel):
    """Voyage data input."""
    imo_number: str
    vessel_name: str
    vessel_type: str = Field("Bulk Carrier", description="Type of vessel")
    cargo_capacity_dwt: float = Field(..., description="Deadweight tonnage")
    reporting_period: str
    noon_report_text: str = Field(..., description="Raw noon report text")
    distance_nm: float
    cargo_mt: float


class ComplianceResponse(BaseModel):
    """Emission compliance report."""
    imo_number: str
    vessel_name: str
    total_fuel_mt: float
    total_co2_mt: float
    cii_value: float
    cii_rating: str
    eeoi: float
    imo_dcs_compliant: bool
    imo_dcs_issues: List[str]
    eu_mrv_compliant: bool
    eu_mrv_issues: List[str]
    status: str


@app.get("/")
async def root():
    return {
        "message": "CarbonStream Emission Compliance API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "version": "1.0.0",
        "services": {
            "parser": "operational",
            "emission_calc": "operational",
            "cii_calc": "operational"
        }
    }


@app.post("/analyze", response_model=ComplianceResponse)
async def analyze_emissions(voyage: VoyageData):
    """
    Analyze voyage data and generate compliance report.
    
    Parses noon report, calculates emissions, and validates against
    IMO DCS and EU MRV requirements.
    """
    try:
        # Parse noon report
        fuel_consumptions = parser.parse_noon_report(voyage.noon_report_text)
        
        if not fuel_consumptions:
            raise HTTPException(
                status_code=400,
                detail="No fuel consumption data found in noon report"
            )
        
        # Calculate total fuel and CO2
        total_fuel = sum(f.quantity_mt for f in fuel_consumptions)
        total_co2 = emission_calc.calculate_co2(fuel_consumptions)
        
        # Calculate CII
        cii_value = cii_calc.calculate_cii(
            total_co2_mt=total_co2,
            cargo_capacity_dwt=voyage.cargo_capacity_dwt,
            distance_nm=voyage.distance_nm
        )
        
        cii_rating = cii_calc.get_cii_rating(cii_value, voyage.vessel_type)
        
        # Calculate EEOI
        eeoi = emission_calc.calculate_eeoi(
            total_co2_mt=total_co2,
            cargo_mt=voyage.cargo_mt,
            distance_nm=voyage.distance_nm
        )
        
        # Create emission report
        report = EmissionReport(
            imo_number=voyage.imo_number,
            vessel_name=voyage.vessel_name,
            reporting_period=voyage.reporting_period,
            total_fuel_mt=total_fuel,
            total_co2_mt=total_co2,
            distance_nm=voyage.distance_nm,
            transport_work_mt_nm=voyage.cargo_mt * voyage.distance_nm,
            eeoi=eeoi,
            cii_rating=cii_rating,
            compliance_status="PENDING"
        )
        
        # Validate compliance
        imo_compliant, imo_issues = validator.validate_imo_dcs(report)
        eu_compliant, eu_issues = validator.validate_eu_mrv(report)
        
        # Determine overall status
        if imo_compliant and eu_compliant:
            status = "COMPLIANT"
        elif cii_rating in ['D', 'E']:
            status = "ACTION_REQUIRED"
        else:
            status = "NON_COMPLIANT"
        
        return ComplianceResponse(
            imo_number=voyage.imo_number,
            vessel_name=voyage.vessel_name,
            total_fuel_mt=total_fuel,
            total_co2_mt=total_co2,
            cii_value=cii_value,
            cii_rating=cii_rating,
            eeoi=eeoi,
            imo_dcs_compliant=imo_compliant,
            imo_dcs_issues=imo_issues,
            eu_mrv_compliant=eu_compliant,
            eu_mrv_issues=eu_issues,
            status=status
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/cii-reference")
async def get_cii_reference():
    """Get CII reference values for different vessel types."""
    return {
        "reference_values_gco2_ton_nm": cii_calc.REFERENCE_CII,
        "rating_boundaries": {
            "A": "< 95% of reference (Superior)",
            "B": "95-105% (Minor)",
            "C": "105-115% (Moderate)",
            "D": "115-125% (Inferior - Action Required)",
            "E": "> 125% (Poor - Action Required)"
        }
    }


@app.get("/emission-factors")
async def get_emission_factors():
    """Get CO2 emission factors for different fuel types."""
    return {
        "factors_ton_co2_per_ton_fuel": emission_calc.EMISSION_FACTORS,
        "source": "IMO 2014 Guidelines on CO2 Emission Calculation"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", 8002)))
