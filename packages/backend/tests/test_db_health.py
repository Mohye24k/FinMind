def test_db_health_requires_auth(client):
    r = client.get("/db-health")
    assert r.status_code == 401


def test_db_health_check(client, auth_header):
    r = client.get("/db-health", headers=auth_header)
    assert r.status_code == 200
    data = r.get_json()
    assert data["status"] == "healthy"
    assert "table_count" in data
    assert data["table_count"] > 0
    assert "total_indexes" in data
    assert "tables" in data
    assert isinstance(data["tables"], list)


def test_db_tables_requires_auth(client):
    r = client.get("/db-health/tables")
    assert r.status_code == 401


def test_db_tables_list(client, auth_header):
    r = client.get("/db-health/tables", headers=auth_header)
    assert r.status_code == 200
    data = r.get_json()
    assert isinstance(data, list)
    assert len(data) > 0
    # Check structure
    table = data[0]
    assert "name" in table
    assert "row_count" in table
    assert table["row_count"] >= 0
