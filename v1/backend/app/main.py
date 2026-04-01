from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routers import links, analytics, qr, webhook, auth, redirect
from .database import engine, Base

Base.metadata.create_all(bind=engine)

app = FastAPI(title="URL Shortener API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(links.router)
app.include_router(analytics.router)
app.include_router(qr.router)
app.include_router(webhook.router)
app.include_router(auth.router)
app.include_router(redirect.router)   # <-- this is the redirect router

@app.get("/")
def root():
    return {"message": "URL Shortener API"}