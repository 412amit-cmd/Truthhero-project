# app/main.py
import yaml
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# --------------------------------------------------
# LOGGER (COMMON FOR ENTIRE PROJECT)
# --------------------------------------------------
from ai_engine.utils.logger_utils import (
    setup_logger,
    enable_file_logging_for_this_run
)

# --------------------------------------------------
# DATABASE
# --------------------------------------------------
from api.core.database import Base, engine

# --------------------------------------------------
# IMPORT MODELS (FOR TABLE CREATION)
# --------------------------------------------------
import api
# IMPORT USER MODEL FIRST (VERY IMPORTANT)
from api.microsoft_auth.app import models as microsoft_user_models

from api.notifications import models as notification_models
# from api.profile_settings import models as profile_models
from api.settings_manage_team import models 
from api.dashboard.truth_score.models import DocumentUpload, DashboardMetrics



# --------------------------------------------------
# LOAD CONFIG (STATIC CONFIG)
# --------------------------------------------------
with open("config.yaml", "r") as f:
    config = yaml.safe_load(f)

# --------------------------------------------------
# LOGGER INIT (GLOBAL)
# --------------------------------------------------
logger = setup_logger("truth_hero")

if config["app"].get("debug", False):
    logger.setLevel("DEBUG")

log_file = enable_file_logging_for_this_run(logger)

logger.info("Truth Hero backend starting")
logger.info(f"Log file created at: {log_file}")
logger.info(f"Environment: {config['app'].get('environment')}")

# --------------------------------------------------
# FASTAPI APP INIT
# --------------------------------------------------
app = FastAPI(
    title=config["app"]["name"],
    debug=config["app"]["debug"]
)

logger.info("FastAPI app initialized")

# --------------------------------------------------
# CORS CONFIG (FROM CONFIG.YAML)
# --------------------------------------------------
if config.get("cors", {}).get("enabled", False):
    app.add_middleware(
        CORSMiddleware,
        allow_origins=config["cors"]["allow_origins"],
        allow_credentials=config["cors"]["allow_credentials"],
        allow_methods=config["cors"]["allow_methods"],
        allow_headers=config["cors"]["allow_headers"],
    )
    logger.info("CORS middleware enabled")
else:
    logger.info("CORS middleware disabled")

# --------------------------------------------------
# DATABASE INIT (POSTGRESQL)
# --------------------------------------------------
logger.info("Initializing database tables")
Base.metadata.create_all(bind=engine)
logger.info("Database tables ready")

# --------------------------------------------------
# ROUTERS IMPORT
# --------------------------------------------------
from api.dashboard.audit_logs.routers import router as audit_router
from api.dashboard.truth_score.dashboard_metrics import router as dashboard_router
from api.draft_review_ai.routers import router as auth_router
from api.microsoft_auth.app.routers.auth import router as microsoft_auth_router
from api.notifications.routers import router as notifications_router


from api.settings_manage_team.routers.team import router as team_router
from api.settings_manage_team.routers.workspace import router as workspace_router
from api.settings_manage_team.routers.permissions import router as permissions_router
from api.home.routers import router as home_router
from api.profile_settings.routers.otp_routers import router as otp_router
from api.profile_settings.routers.profile import router as profile_router

# --------------------------------------------------
# ROUTERS REGISTRATION
# --------------------------------------------------
logger.info("Registering API routers")

app.include_router(auth_router)
app.include_router(audit_router)
app.include_router(dashboard_router)
app.include_router(microsoft_auth_router)
app.include_router(home_router)
app.include_router(notifications_router)
app.include_router(team_router)
app.include_router(workspace_router)
app.include_router(permissions_router)
app.include_router(otp_router)
app.include_router(profile_router)

logger.info("All routers registered successfully")

# --------------------------------------------------
# ROOT ENDPOINT
# --------------------------------------------------
@app.get("/")
def root():
    logger.info("Root endpoint accessed")
    return {
        "status": "ok",
        "app": config["app"]["name"],
        "environment": config["app"]["environment"],
        "services": [
            "auth",
            "microsoft_auth",
            "audit_logs",
            "dashboard",
            "notifications",
            "settings",
            "home"
        ]
    }

# --------------------------------------------------
# STARTUP / SHUTDOWN EVENTS (OPTIONAL BUT GOOD)
# --------------------------------------------------
@app.on_event("startup")
async def on_startup():
    logger.info("Application startup complete")

@app.on_event("shutdown")
async def on_shutdown():
    logger.warning("Application shutting down")
