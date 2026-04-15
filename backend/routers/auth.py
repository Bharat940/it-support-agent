from fastapi import APIRouter, Request, Form, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlmodel import Session, select
from ..database import get_session
from ..models import User
from ..deps import templates

router = APIRouter()

# Get login page 
@router.get("/login", response_class=HTMLResponse)
async def login_get(request: Request):
    return templates.TemplateResponse(request=request, name="login.html", context={"request": request})

# Post login by checking the database for user and role 
@router.post("/login")
async def login_post(request: Request, email: str = Form(...), password: str = Form(...), session: Session = Depends(get_session)):
    # Check database for user
    statement = select(User).where(User.email == email, User.password == password)
    user = session.exec(statement).first()

    if user and user.role == "admin":
        request.session["user"] = email
        return RedirectResponse(url="/admin/users", status_code=303)
    
    error_msg = "Invalid credentials or unauthorized (Admin only)"
    return templates.TemplateResponse(request=request, name="login.html", context={"request": request, "error": error_msg})

# Logout api Endpoint 
@router.get("/logout")
async def logout(request: Request):
    request.session.clear()
    return RedirectResponse(url="/admin/login")
