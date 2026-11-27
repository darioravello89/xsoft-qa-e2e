"""La unión por impacto conserva el catálogo y los controles del runner."""

import pytest

from framework import cli
from framework.catalog import select_cases
from framework.errors import QAError


def cases():
    return [
        {"id": "XG-VEN-001", "product": "xgestion", "status": "implemented", "tags": ["ventas", "smoke"]},
        {"id": "XG-VEN-002", "product": "xgestion", "status": "implemented", "tags": ["ventas"]},
        {"id": "XG-VEN-003", "product": "xgestion", "status": "planned", "tags": ["ventas"]},
    ]


def test_impact_union_is_exact_and_deduplicates():
    selected = select_cases(cases(), "xgestion", None, None,
                            scenario_ids=["XG-VEN-002", "XG-VEN-001", "XG-VEN-001"])
    assert [case["id"] for case in selected] == ["XG-VEN-001", "XG-VEN-002"]


@pytest.mark.parametrize("ids", [[], ["XG-VEN-003"], ["XG-VEN-999"]])
def test_impact_union_rejects_empty_unknown_and_planned(ids):
    with pytest.raises(QAError):
        select_cases(cases(), "xgestion", None, None, scenario_ids=ids)


def test_cli_forwards_union_to_the_existing_isolated_runner(monkeypatch, tmp_path):
    observed = {}

    def fake_run(root, product, group, scenario, dry_run, **options):
        observed.update(root=root, product=product, group=group, scenario=scenario,
                        dry_run=dry_run, **options)
        return 0

    monkeypatch.setattr(cli, "run", fake_run)
    assert cli.main(["run", "--scenarios", "XG-VEN-001", "XG-VEN-002", "--dry-run"], root=tmp_path) == 0
    assert observed["scenario_ids"] == ["XG-VEN-001", "XG-VEN-002"]
    assert observed["group"] is None and observed["scenario"] is None
    assert observed["dry_run"] is True


def test_cli_does_not_combine_group_and_union():
    with pytest.raises(SystemExit):
        cli.parser().parse_args(["run", "--group", "ventas", "--scenarios", "XG-VEN-001"])
