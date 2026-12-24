import os,secrets,base64,binascii
from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI,Depends,Header,HTTPException,Query
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel,Field,ConfigDict
from .domain import Telemetry,exhaustive_check
from .model import train
from .service import Engine
from .store import Store
from .vision import inspect_image, compare_images
from .assurance import fuse, forecast, proof_fusion
from .limits import BodyLimit
from .hydraulic import model_info, infer
from .deep_runtime import available, compare_deep, DeepBusy
from . import __version__

class SensorInput(BaseModel):
    model_config=ConfigDict(extra="forbid",allow_inf_nan=False)
    asset:str=Field(min_length=1,max_length=80)
    temperature:float
    vibration:float
    pressure:float
    load:float
    age_seconds:float=0

class ImageInput(BaseModel):
    model_config=ConfigDict(extra="forbid")
    image_base64:str=Field(max_length=2_670_000)

class MeasuredInput(BaseModel):
    model_config=ConfigDict(extra="forbid",allow_inf_nan=False)
    features:list[float]=Field(min_length=40,max_length=40)

class CompareInput(BaseModel):
    model_config=ConfigDict(extra="forbid")
    reference_base64:str=Field(min_length=1,max_length=2_670_000)
    image_base64:str=Field(min_length=1,max_length=2_670_000)

class FusionInput(CompareInput):
    telemetry:SensorInput

def decode_image(value):
    return base64.b64decode(value,validate=True)

def create_app(db_path=None,api_key=None):
    token=api_key if api_key is not None else os.getenv("AXIOMYN_API_KEY","")
    @asynccontextmanager
    async def lifespan(app):
        model,metrics=train()
        app.state.metrics=metrics
        app.state.store=Store(db_path or os.getenv("AXIOMYN_DB","data/axiomyn.db"))
        app.state.engine=Engine(model,app.state.store)
        app.state.proof_count=exhaustive_check()
        app.state.fusion_proof_count=proof_fusion()
        yield
    app=FastAPI(title="Axiomyn | Industrial decision assurance",version=__version__,lifespan=lifespan)
    app.add_middleware(BodyLimit, max_bytes=5_600_000)
    def authorize(x_api_key:str|None=Header(default=None)):
        if not token: raise HTTPException(503,"Write API disabled; configure AXIOMYN_API_KEY")
        if not secrets.compare_digest((x_api_key or "").encode(),token.encode()): raise HTTPException(401,"Invalid API key")
    auth=[Depends(authorize)]
    @app.get("/health")
    def health(): return dict(status="ok",mode="SHADOW",version=__version__)
    @app.get("/api/demo/metrics")
    def demo_metrics(): return dict(model=app.state.metrics,policy_cases_verified=app.state.proof_count,mode="SHADOW")
    @app.post("/api/demo/evaluate")
    def demo(data:SensorInput): return app.state.engine.evaluate(Telemetry(**data.model_dump()),persist=False)
    @app.post("/api/demo/compare")
    def compare(data:CompareInput):
        try: return compare_images(decode_image(data.reference_base64),decode_image(data.image_base64))
        except (ValueError,OSError,binascii.Error,Warning) as exc: raise HTTPException(400,"Invalid or unsupported image pair") from exc
    @app.post("/api/demo/deep-compare")
    def deep_compare(data:CompareInput):
        if not available(): raise HTTPException(503,"Deep vision weights unavailable")
        try: return compare_deep(decode_image(data.reference_base64),decode_image(data.image_base64))
        except DeepBusy as exc: raise HTTPException(429,"Deep vision is busy; retry") from exc
        except RuntimeError as exc: raise HTTPException(503,"Deep model runtime unavailable") from exc
        except (ValueError,OSError,binascii.Error,Warning) as exc: raise HTTPException(400,"Invalid or unsupported image pair") from exc
    @app.post("/api/demo/fusion")
    def fusion(data:FusionInput):
        try:
            visual=compare_images(decode_image(data.reference_base64),decode_image(data.image_base64))
            event=app.state.engine.evaluate(Telemetry(**data.telemetry.model_dump()),persist=False)
            return fuse(event,visual)
        except (ValueError,OSError,binascii.Error,Warning) as exc: raise HTTPException(400,"Invalid or unsupported image pair") from exc
    @app.get("/api/demo/hydraulic/model")
    def measured_model(): return model_info()
    @app.post("/api/demo/hydraulic/predict")
    def measured_predict(data:MeasuredInput):
        try: return infer(data.features)
        except ValueError as exc: raise HTTPException(400,str(exc)) from exc
    @app.get("/api/demo/capabilities")
    def capabilities():
        return dict(version=__version__,mode="SHADOW",policy_cases=app.state.proof_count,fusion_cases=app.state.fusion_proof_count,vision="registered-reference-v2",deep_vision="ONNX DINOv2 available" if available() else "offline research adapter",execution=False,persistence="disabled for public preview",protected_api_enabled=bool(token))
    @app.get("/api/metrics",dependencies=auth)
    def metrics(): return dict(model=app.state.metrics,policy_cases_verified=app.state.proof_count,audit=app.state.store.audit(),mode="SHADOW")
    @app.post("/api/events",dependencies=auth,status_code=201)
    def ingest(data:SensorInput): return app.state.engine.evaluate(Telemetry(**data.model_dump()))
    @app.get("/api/events",dependencies=auth)
    def events(limit:int=Query(50,ge=1,le=200)): return app.state.store.recent(limit)
    @app.get("/api/audit",dependencies=auth)
    def audit(): return app.state.store.audit()
    @app.post("/api/vision",dependencies=auth)
    def vision(data:ImageInput):
        try: return inspect_image(base64.b64decode(data.image_base64,validate=True))
        except (ValueError,OSError,binascii.Error,Warning) as exc: raise HTTPException(400,"Invalid or unsupported image") from exc
    root=Path(__file__).parent/"static"
    app.mount("/static",StaticFiles(directory=root),name="static")
    @app.api_route("/",methods=["GET","HEAD"],include_in_schema=False)
    def index(): return FileResponse(root/"index.html")
    return app
app=create_app()
