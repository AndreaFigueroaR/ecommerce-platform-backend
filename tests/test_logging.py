import json
import pytest


def get_json_log(captured):
    printed_lines = captured.out.strip().split("\n")
    last_log_line = printed_lines[-1]
    try:
        return json.loads(last_log_line)
    except json.JSONDecodeError:
        pytest.fail(f"El log capturado no es un JSON válido: {last_log_line}")


def test_logging_middleware_outputs_structured_json(client, capsys):
    response = client.get("/cart/1")
    assert response.status_code == 200

    captured = (
        capsys.readouterr()
    )  # Capturamos todo lo que la aplicación imprimió en la terminal
    log_data = get_json_log(captured)

    assert log_data["method"] == "GET"
    assert log_data["path"] == "/cart/1"
    assert log_data["event"] == "request_completed"
    assert "status_code" in log_data
    assert log_data["status_code"] == 200
    assert "process_time_ms" in log_data
    assert "timestamp" in log_data
    assert "level" in log_data
    assert log_data["level"] == "info"
