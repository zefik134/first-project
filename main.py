from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routs.usersroute import users
from routs.ordersroute import orders

app = FastAPI()

app.add_middleware(CORSMiddleware, allow_methods=["*"], allow_origins=["*"])

app.include_router(users)
app.include_router(orders)
