
from types import SimpleNamespace
from unittest.mock import MagicMock

import pandas as pd

from scripts import carbon_mapper_ingestion as ingestion


def test_get_existing_plume_ids():
    """Existing plume IDs should be returned as strings."""
    client = MagicMock()

    rows = [
        SimpleNamespace(plume_id="P001"),
        SimpleNamespace(plume_id="P002"),
        SimpleNamespace(plume_id=123),
    ]

    client.query.return_value.result.return_value = rows

    result = ingestion.get_existing_plume_ids(client)

    assert result == {"P001", "P002", "123"}
    client.query.assert_called_once()


def test_fetch_incremental_data(monkeypatch):
    """Old and duplicate records should be excluded."""
    monkeypatch.setattr(
        ingestion,
        "get_existing_plume_ids",
        lambda client: {"P003"},
    )

    first_response = MagicMock()
    first_response.text = (
        "plume_id,gas\n"
        "P001,CH4\n"
        "P002,CH4\n"
        "P002,CH4\n"
    )

    second_response = MagicMock()
    second_response.text = (
        "plume_id,gas\n"
        "P003,CH4\n"
        "P004,CH4\n"
    )

    session = MagicMock()
    session.get.side_effect = [first_response, second_response]

    monkeypatch.setattr(
        ingestion,
        "create_session",
        lambda: session,
    )

    result = ingestion.fetch_incremental_data(
        client=MagicMock(),
        limit=3,
    )

    assert result["plume_id"].tolist() == ["P001", "P002"]
    assert len(result) == 2
    assert "P003" not in result["plume_id"].values


def test_merge_into_bigquery_with_empty_data():
    """Empty data should not be uploaded to BigQuery."""
    client = MagicMock()
    empty_df = pd.DataFrame()

    ingestion.merge_into_bigquery(client, empty_df)

    client.load_table_from_dataframe.assert_not_called()

