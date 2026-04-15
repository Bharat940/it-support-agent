import random
import string
from fastapi import APIRouter, Request, Form, Depends, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlmodel import Session, select

from ..database import get_session
from ..models import User
from ..deps import templates

router = APIRouter()

# Get all users from the database and display them in a table 
@router.get("/users", response_class=HTMLResponse)
async def get_users(request: Request, search: str = None, session: Session = Depends(get_session)):
    query = select(User)
    if search:
        query = query.where(User.email.contains(search))
    users = session.exec(query).all()
    
    # Retrieve any flash messages
    flash = request.session.pop("flash", None)
    flash_password = request.session.pop("flash_password", None)
    
    return templates.TemplateResponse(request=request, name="users.html", context={"request": request, "users": users, "flash": flash, "flash_password": flash_password, "search": search})

# Get create user page 
@router.get("/users/create", response_class=HTMLResponse)
async def create_user_get(request: Request):
    return templates.TemplateResponse(request=request, name="create_user.html", context={"request": request})

# Post create user by checking the database for user and role 
@router.post("/users/create")
async def create_user_post(request: Request, email: str = Form(...), role: str = Form(...), session: Session = Depends(get_session)):
    existing = session.exec(select(User).where(User.email == email)).first()
    if existing:
        request.session["flash"] = "User with this email already exists."
        return RedirectResponse(url="/admin/users/create", status_code=303)

    auto_password = ''.join(random.choices(string.ascii_letters + string.digits, k=12))
    user = User(email=email, role=role, status="active", password=auto_password)
    session.add(user)
    session.commit()
    
    request.session["flash"] = f"User {email} ({role}) created successfully."
    request.session["flash_password"] = auto_password
    return RedirectResponse(url="/admin/users", status_code=303)

# Post reset password by checking the database for user and role 
@router.post("/users/{user_id}/reset-password")
async def reset_password(request: Request, user_id: int, session: Session = Depends(get_session)):
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
        
    new_password = ''.join(random.choices(string.ascii_letters + string.digits, k=10))
    user.password = new_password
    session.add(user)
    session.commit()
    
    request.session["flash"] = f"Password for {user.email} has been reset."
    request.session["flash_password"] = new_password
    return RedirectResponse(url="/admin/users", status_code=303)

# Post deactivate user by checking the database for user and role 
@router.post("/users/{user_id}/deactivate")
async def deactivate_user(request: Request, user_id: int, session: Session = Depends(get_session)):
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
        
    user.status = "inactive"
    session.add(user)
    session.commit()
    
    request.session["flash"] = f"User {user.email} has been deactivated."
    return RedirectResponse(url="/admin/users", status_code=303)

# Post reactivate user by checking the database for user and role 
@router.post("/users/{user_id}/reactivate")
async def reactivate_user(request: Request, user_id: int, session: Session = Depends(get_session)):
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
        
    user.status = "active"
    session.add(user)
    session.commit()
    
    request.session["flash"] = f"User {user.email} has been reactivated."
    return RedirectResponse(url="/admin/users", status_code=303)

# Post delete user by checking the database for user and role 
@router.post("/users/{user_id}/delete")
async def delete_user(request: Request, user_id: int, session: Session = Depends(get_session)):
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    email = user.email
    session.delete(user)
    session.commit()
    
    request.session["flash"] = f"User {email} has been permanently deleted."
    return RedirectResponse(url="/admin/users", status_code=303)

# Get assign license page 
@router.get("/users/{user_id}/assign-license", response_class=HTMLResponse)
async def assign_license_get(request: Request, user_id: int, session: Session = Depends(get_session)):
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
        
    return templates.TemplateResponse(request=request, name="assign_license.html", context={"request": request, "user": user})

# Post assign license by checking the database for user and role 
@router.post("/users/{user_id}/assign-license")
async def assign_license_post(request: Request, user_id: int, license: str = Form(...), session: Session = Depends(get_session)):
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
        
    user.license = license
    session.add(user)
    session.commit()
    
    request.session["flash"] = f"License {license} assigned to {user.email}."
    return RedirectResponse(url="/admin/users", status_code=303)
