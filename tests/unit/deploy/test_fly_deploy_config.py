"""Validate Fly.io deployment assets against the current Docker and API layout."""

import json
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[3]
FLY_DIR = REPO_ROOT / "deploy" / "fly"
DOCKERFILE = REPO_ROOT / "docker" / "mindsdb.Dockerfile"


@pytest.fixture(scope="module")
def fly_toml_text() -> str:
    return (FLY_DIR / "fly.toml").read_text()


@pytest.fixture(scope="module")
def fly_mindsdb_config() -> dict:
    return json.loads((FLY_DIR / "mindsdb_config.fly.json").read_text())


def test_fly_toml_build_points_at_fly_docker_target(fly_toml_text: str) -> None:
    assert "docker/mindsdb.Dockerfile" in fly_toml_text
    assert "build-target = 'fly'" in fly_toml_text or 'build-target = "fly"' in fly_toml_text


def test_fly_toml_http_health_check_matches_api(fly_toml_text: str) -> None:
    assert "internal_port = 47334" in fly_toml_text
    assert "/api/util/ping" in fly_toml_text
    assert "method = 'GET'" in fly_toml_text or 'method = "GET"' in fly_toml_text


def test_fly_toml_storage_env_aligns_with_volume_mount(fly_toml_text: str) -> None:
    assert "MINDSDB_STORAGE_DIR = '/data/mdb_storage'" in fly_toml_text
    assert "destination = '/data'" in fly_toml_text
    assert "source = 'mdb_storage'" in fly_toml_text


def test_fly_mindsdb_config_http_binding(fly_mindsdb_config: dict) -> None:
    http = fly_mindsdb_config["api"]["http"]
    assert http["host"] == "0.0.0.0"
    assert str(http["port"]) == "47334"
    assert http["server"]["type"] == "waitress"


def test_fly_mindsdb_config_storage_path(fly_mindsdb_config: dict) -> None:
    assert fly_mindsdb_config["paths"]["root"] == "/data/mdb_storage"


def test_dockerfile_defines_fly_target() -> None:
    dockerfile = DOCKERFILE.read_text()
    assert "FROM extras AS fly" in dockerfile
    assert "deploy/fly/mindsdb_config.fly.json" in dockerfile
    assert "--api=http" in dockerfile
    assert "--no_studio" in dockerfile