import pytest
from decimal import Decimal
from parser import FreightParser

# Sample raw text mimicking a complex Bill of Lading
SAMPLE_BL_TEXT = """
Bill of Lading No.: ONEYDXBF07691600
Port of Loading: JEBEL ALI
Port of Discharge: TEMA, GHANA
Description of Goods: 600 CARTONS CAR NEW SPARE PARTS
Gross Weight: 48,289.920 Kgs
Containers:
TRHU4488119 40HC
"""

def test_freight_parser_success():
    """Verify parser extracts correct data from standard BL text."""
    parser = FreightParser()
    result = parser.extract_bl_data(SAMPLE_BL_TEXT, username="test_user")

    # Assertions to close 'gaps' in data extraction
    assert result.bl_number == "ONEYDXBF07691600"
    assert result.username == "test_user"
    assert result.total_gross_weight == Decimal("48289.920") # Exact precision
    assert "600 CARTONS" in result.raw_description #
    assert len(result.containers) == 1
    assert result.containers[0].container_number == "TRHU4488119"

def test_freight_parser_missing_data():
    """Verify parser handles missing fields gracefully."""
    minimal_text = "No. : BL123456789"
    result = FreightParser.extract_bl_data(minimal_text, username="admin")
    
    assert result.bl_number == "BL123456789"
    assert result.total_gross_weight is None
    assert result.containers == []