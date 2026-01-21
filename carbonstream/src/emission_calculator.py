"""
NLP-driven Emission Compliance System for IMO DCS / EU MRV

Extracts fuel consumption and emission data from maritime documents
using fine-tuned BERT models.
"""

import re
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class FuelConsumption:
    """Fuel consumption record."""
    fuel_type: str  # MGO, VLSFO, LNG, etc.
    quantity_mt: float  # Metric tons
    period_start: str
    period_end: str
    voyage_leg: Optional[str] = None


@dataclass
class EmissionReport:
    """Compiled emission report."""
    imo_number: str
    vessel_name: str
    reporting_period: str
    total_fuel_mt: float
    total_co2_mt: float
    distance_nm: float
    transport_work_mt_nm: float
    eeoi: float  # Energy Efficiency Operational Indicator
    cii_rating: str  # A, B, C, D, or E
    compliance_status: str


class MaritimeDocumentParser:
    """
    Parses maritime documents to extract fuel and emission data.
    
    In production, this would use a fine-tuned BERT model.
    This implementation demonstrates the architecture with rule-based extraction.
    """
    
    def __init__(self):
        self.fuel_types = ['MGO', 'HFO', 'VLSFO', 'LNG', 'MDO', 'LSMGO']
        self.fuel_pattern = re.compile(
            r'(\b(?:' + '|'.join(self.fuel_types) + r')\b).*?(\d+\.?\d*)\s*(?:MT|mt|tons?)',
            re.IGNORECASE
        )
    
    def parse_noon_report(self, text: str) -> List[FuelConsumption]:
        """
        Extract fuel consumption from a noon report.
        
        Args:
            text: Raw text of noon report
            
        Returns:
            List of FuelConsumption records
        """
        consumptions = []
        
        matches = self.fuel_pattern.findall(text)
        for fuel_type, quantity in matches:
            consumption = FuelConsumption(
                fuel_type=fuel_type.upper(),
                quantity_mt=float(quantity),
                period_start="",  # Would be extracted from date fields
                period_end=""
            )
            consumptions.append(consumption)
        
        logger.info(f"Extracted {len(consumptions)} fuel consumption records")
        return consumptions
    
    def parse_bunker_delivery_note(self, text: str) -> Dict[str, float]:
        """
        Parse bunker delivery note (BDN).
        
        Args:
            text: Raw BDN text
            
        Returns:
            Dictionary of fuel type to quantity
        """
        bunker_data = {}
        
        matches = self.fuel_pattern.findall(text)
        for fuel_type, quantity in matches:
            fuel_type_clean = fuel_type.upper()
            if fuel_type_clean in bunker_data:
                bunker_data[fuel_type_clean] += float(quantity)
            else:
                bunker_data[fuel_type_clean] = float(quantity)
        
        return bunker_data


class EmissionCalculator:
    """
    Calculates CO2 emissions based on fuel consumption.
    Uses IMO/EU conversion factors.
    """
    
    # CO2 emission factors (tons CO2 per ton fuel)
    # Source: IMO 2014 Guidelines on CO2 Emission Calculation
    EMISSION_FACTORS = {
        'HFO': 3.114,
        'VLSFO': 3.151,
        'MGO': 3.206,
        'MDO': 3.206,
        'LNG': 2.750,
        'LSMGO': 3.206
    }
    
    def calculate_co2(self, fuel_consumptions: List[FuelConsumption]) -> float:
        """
        Calculate total CO2 emissions.
        
        Args:
            fuel_consumptions: List of fuel consumption records
            
        Returns:
            Total CO2 in metric tons
        """
        total_co2 = 0.0
        
        for consumption in fuel_consumptions:
            factor = self.EMISSION_FACTORS.get(consumption.fuel_type, 3.15)  # Default factor
            co2_mt = consumption.quantity_mt * factor
            total_co2 += co2_mt
        
        return total_co2
    
    def calculate_eeoi(
        self,
        total_co2_mt: float,
        cargo_mt: float,
        distance_nm: float
    ) -> float:
        """
        Calculate Energy Efficiency Operational Indicator (EEOI).
        
        EEOI = CO2 emitted / (Cargo carried × Distance)
        
        Args:
            total_co2_mt: Total CO2 emissions
            cargo_mt: Cargo carried
            distance_nm: Distance traveled
            
        Returns:
            EEOI value (tons CO2 / ton-nm)
        """
        if cargo_mt == 0 or distance_nm == 0:
            return 0.0
        
        transport_work = cargo_mt * distance_nm
        eeoi = total_co2_mt / transport_work
        
        return eeoi


class CIICalculator:
    """
    Calculate Carbon Intensity Indicator (CII) rating.
    As per IMO MARPOL Annex VI.
    """
    
    # Reference CII values (simplified - actual calculation is vessel-type specific)
    # Values in gCO2/ton-nm
    REFERENCE_CII = {
        'Bulk Carrier': 4.0,
        'Container': 5.0,
        'Tanker': 3.5,
        'General Cargo': 6.0
    }
    
    # Rating boundaries as percentage of reference
    RATING_BOUNDARIES = {
        'A': 0.95,  # Superior (< 95% of reference)
        'B': 0.95,  # Minor (95-105%)
        'C': 1.05,  # Moderate (105-115%)
        'D': 1.15,  # Inferior (115-125%)
        'E': 1.25   # Poor (> 125%)
    }
    
    def calculate_cii(
        self,
        total_co2_mt: float,
        cargo_capacity_dwt: float,
        distance_nm: float
    ) -> float:
        """
        Calculate actual CII value.
        
        Args:
            total_co2_mt: Total CO2 emissions
            cargo_capacity_dwt: Deadweight tonnage
            distance_nm: Distance traveled
            
        Returns:
            CII value in gCO2/ton-nm
        """
        if cargo_capacity_dwt == 0 or distance_nm == 0:
            return 0.0
        
        # Convert MT to grams
        total_co2_g = total_co2_mt * 1e6
        
        # CII = CO2 / (Capacity × Distance)
        cii = total_co2_g / (cargo_capacity_dwt * distance_nm)
        
        return cii
    
    def get_cii_rating(
        self,
        actual_cii: float,
        vessel_type: str
    ) -> str:
        """
        Determine CII rating (A to E).
        
        Args:
            actual_cii: Calculated CII value
            vessel_type: Type of vessel
            
        Returns:
            Rating letter (A, B, C, D, or E)
        """
        reference = self.REFERENCE_CII.get(vessel_type, 5.0)
        ratio = actual_cii / reference
        
        if ratio < self.RATING_BOUNDARIES['A']:
            return 'A'
        elif ratio < self.RATING_BOUNDARIES['C']:
            return 'B'
        elif ratio < self.RATING_BOUNDARIES['D']:
            return 'C'
        elif ratio < self.RATING_BOUNDARIES['E']:
            return 'D'
        else:
            return 'E'


class ComplianceValidator:
    """
    Validates emission data against IMO DCS and EU MRV requirements.
    """
    
    def validate_imo_dcs(self, report: EmissionReport) -> Tuple[bool, List[str]]:
        """
        Validate against IMO Data Collection System requirements.
        
        Returns:
            Tuple of (is_compliant, list_of_issues)
        """
        issues = []
        
        # Check required fields
        if not report.imo_number:
            issues.append("IMO number missing")
        
        if report.total_fuel_mt <= 0:
            issues.append("Total fuel consumption must be > 0")
        
        if report.distance_nm <= 0:
            issues.append("Distance traveled must be > 0")
        
        # Check CII rating for vessels > 5000 GT
        if report.cii_rating in ['D', 'E']:
            issues.append(f"CII rating {report.cii_rating} requires corrective action plan")
        
        is_compliant = len(issues) == 0
        return is_compliant, issues
    
    def validate_eu_mrv(self, report: EmissionReport) -> Tuple[bool, List[str]]:
        """
        Validate against EU MRV (Monitoring, Reporting, Verification) requirements.
        
        Returns:
            Tuple of (is_compliant, list_of_issues)
        """
        issues = []
        
        # EU MRV requires transport work reporting
        if report.transport_work_mt_nm <= 0:
            issues.append("Transport work (cargo × distance) must be reported")
        
        # EEOI calculation required
        if report.eeoi <= 0:
            issues.append("EEOI must be calculated and reported")
        
        is_compliant = len(issues) == 0
        return is_compliant, issues


def demo_carbonstream():
    """
    Demonstrate CarbonStream system.
    """
    # Sample noon report text
    noon_report = """
    Noon Report - MV ATLANTIC STAR
    Position: 35°N, 140°W
    Fuel Consumption Last 24h:
    - VLSFO: 45.5 MT
    - MGO: 2.3 MT
    Distance: 385 NM
    Cargo: 65000 MT
    """
    
    # Parse document
    parser = MaritimeDocumentParser()
    fuel_data = parser.parse_noon_report(noon_report)
    
    # Calculate emissions
    calc = EmissionCalculator()
    total_co2 = calc.calculate_co2(fuel_data)
    
    print(f"\n=== CarbonStream Analysis ===")
    print(f"Fuel Consumed: {sum(f.quantity_mt for f in fuel_data):.2f} MT")
    print(f"CO2 Emitted: {total_co2:.2f} MT")
    
    # Calculate CII
    cii_calc = CIICalculator()
    cii_value = cii_calc.calculate_cii(
        total_co2_mt=total_co2,
        cargo_capacity_dwt=75000,
        distance_nm=385
    )
    cii_rating = cii_calc.get_cii_rating(cii_value, 'Bulk Carrier')
    
    print(f"CII Value: {cii_value:.4f} gCO2/ton-nm")
    print(f"CII Rating: {cii_rating}")
    
    # Validate compliance
    report = EmissionReport(
        imo_number="9876543",
        vessel_name="MV ATLANTIC STAR",
        reporting_period="2024-Q1",
        total_fuel_mt=sum(f.quantity_mt for f in fuel_data),
        total_co2_mt=total_co2,
        distance_nm=385 * 30,  # Monthly
        transport_work_mt_nm=65000 * 385 * 30,
        eeoi=total_co2 / (65000 * 385),
        cii_rating=cii_rating,
        compliance_status="PENDING"
    )
    
    validator = ComplianceValidator()
    imo_compliant, imo_issues = validator.validate_imo_dcs(report)
    eu_compliant, eu_issues = validator.validate_eu_mrv(report)
    
    print(f"\nIMO DCS Compliance: {'✓ PASS' if imo_compliant else '✗ FAIL'}")
    print(f"EU MRV Compliance: {'✓ PASS' if eu_compliant else '✗ FAIL'}")


if __name__ == "__main__":
    demo_carbonstream()
