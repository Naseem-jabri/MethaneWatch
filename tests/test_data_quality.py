import pandas as pd
import pytest

from scripts.carbon_mapper_ingestion import check_data_quality


def test_valid_data():
    """Valid data should pass the quality check."""
    df = pd.DataFrame(
        {
            "plume_id": ["P001", "P002", "P003"],
            "gas": ["CH4", "CH4", "CH4"],
        }
    )

    check_data_quality(df)


def test_empty_dataframe():
    """Empty data should raise ValueError."""
    df = pd.DataFrame()

    with pytest.raises(ValueError, match="no records"):
        check_data_quality(df)


def test_missing_plume_id_column():
    """Missing plume_id column should raise ValueError."""
    df = pd.DataFrame(
        {
            "gas": ["CH4", "CH4"],
        }
    )

    with pytest.raises(ValueError, match="plume_id column is missing"):
        check_data_quality(df)


def test_missing_plume_id_values():
    """Missing plume_id values should raise ValueError."""
    df = pd.DataFrame(
        {
            "plume_id": ["P001", None, "P003"],
        }
    )

    with pytest.raises(ValueError, match="missing plume_id"):
        check_data_quality(df)


def test_duplicate_plume_ids():
    """Duplicate plume IDs should raise ValueError."""
    df = pd.DataFrame(
        {
            "plume_id": ["P001", "P002", "P001"],
        }
    )

    with pytest.raises(ValueError, match="duplicate plume IDs"):
        check_data_quality(df)


def test_data_without_gas_column():
    """Data without gas column should still pass."""
    df = pd.DataFrame(
        {
            "plume_id": ["P001", "P002"],
        }
    )

    check_data_quality(df)
