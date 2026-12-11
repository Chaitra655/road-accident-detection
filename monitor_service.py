"""Standalone 24/7 headless CCTV monitoring & automatic alert service."""

import signal
import sys
import time

import config
from utils.camera_manager import CameraManager
from utils.database import ensure_default_setup_records, init_db
from utils.notifier import dispatch_incident_alerts

_LOGGER = config.configure_logging()


def run_monitoring_service(heartbeat_seconds: float = 30.0) -> None:
    """Run continuous 24/7 CCTV monitoring workers with safe signal shutdown."""
    config.ensure_directories()
    init_db(config.DB_PATH)
    ensure_default_setup_records(config.DB_PATH)

    def _on_incident(incident):
        _LOGGER.warning(
            "Verified accident %s on %s (%s). Dispatching emergency alerts...",
            incident.get("incident_code"),
            incident.get("camera_code"),
            incident.get("location_name"),
        )
        dispatch_incident_alerts(
            incident,
            base_url=config.PUBLIC_BASE_URL,
            simulation_mode=config.SIMULATION_MODE_DEFAULT,
            db_path=config.DB_PATH,
        )

    manager = CameraManager(
        db_path=config.DB_PATH,
        model_path=config.MODEL_PATH,
        evidence_root=config.EVIDENCE_DIR,
        on_incident_created=_on_incident,
    )
    manager.start_supervisor(auto_start_cameras=True)

    stopping = False

    def _handle_signal(signum, _frame):
        nonlocal stopping
        _LOGGER.info("Received signal %s; shutting down 24/7 monitoring safely...", signum)
        stopping = True

    signal.signal(signal.SIGINT, _handle_signal)
    if hasattr(signal, "SIGTERM"):
        signal.signal(signal.SIGTERM, _handle_signal)

    _LOGGER.info("24/7 Road Accident Monitoring Service is RUNNING. Press Ctrl+C to stop.")
    try:
        while not stopping:
            health = manager.get_health_status()
            _LOGGER.info(
                "Health: %s | Online=%d Reconnecting=%d Offline=%d Frames=%d Restarts=%d",
                health["service_status"],
                health["online_cameras"],
                health["reconnecting_cameras"],
                health["offline_cameras"],
                health["total_frames_processed"],
                health["worker_restarts"],
            )
            for _ in range(int(max(1, heartbeat_seconds))):
                if stopping:
                    break
                time.sleep(1.0)
    finally:
        manager.stop_all()
        _LOGGER.info("24/7 Monitoring Service stopped cleanly.")


if __name__ == "__main__":
    if "--check" in sys.argv:
        init_db(config.DB_PATH)
        ensure_default_setup_records(config.DB_PATH)
        mgr = CameraManager()
        print("24/7 Service Readiness Check PASSED:", mgr.get_health_status())
    else:
        run_monitoring_service()
