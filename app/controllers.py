from fastapi import APIRouter, HTTPException, status, Request, Depends, Form, Response
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
from pydantic import BaseModel

from app.services.mail_services import (
    send_test_mail,
    send_welcome_mail,
    send_password_reset_mail,
)

from app.services.exchange_services import get_exchange_rate

from app.database import get_db
from app.models import (
    Graduate,
    Announcement,
    JobPosting,
    Application,
    GraduateInput,
    GraduateRegisterInput,
    GraduatePartialUpdate,
    GraduateProfile,
    AnnouncementInput,
    AnnouncementProfile,
    JobPostingInput,
    JobPostingProfile,
    ApplicationInput,
    hash_password,
    verify_password,
)
from app.auth import SESSION_COOKIE_NAME, create_session_token, require_role

# --- Pydantic Şemaları ---
class ApplicationProfile(BaseModel):
    id: int
    job_posting_id: int
    graduate_id: int
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


router = APIRouter()

# HTML Şablon Motoru Tanımı
templates = Jinja2Templates(directory="templates")

# --- Hafta 2: Temel Rotalar ---
@router.get("/", tags=["System Status"])
def health_check():
    return {"status": "Online", "architecture": "MVC Pattern Active", "system": "Alumni Tracking System"}

@router.get("/hello", tags=["System Status"])
def index_greet():
    return "Greetings from Alumni MVC Service!"

@router.get("/hello/{name}", tags=["System Status"])
def personalized_greet(name: str):
    return f"Welcome aboard to MVC architecture, {name}!"

@router.get("/sum/{a}/{b}", tags=["Calculations"])
def compute_sum(a: int, b: int):
    return {"operand_1": a, "operand_2": b, "total": a + b}

@router.get("/about", tags=["System Status"])
def project_manifesto():
    return {"module": "Web Programming", "pattern": "MVC", "author": "Zeynep Altun"}


# --- Hafta 3 & 4: Gerçek Veritabanı Üzerinden Mezunlar (Graduates) CRUD Operasyonları ---
@router.get("/api/users", response_model=List[GraduateProfile], tags=["User Management"])
def list_graduates(db: Session = Depends(get_db)):
    return db.query(Graduate).all()

@router.get("/api/users/{user_id}", response_model=GraduateProfile, tags=["User Management"])
def fetch_graduate(user_id: int, db: Session = Depends(get_db)):
    match = db.query(Graduate).filter(Graduate.id == user_id).first()
    if not match:
        raise HTTPException(status_code=404, detail="Graduate record not found.")
    return match

@router.post("/api/users", status_code=status.HTTP_201_CREATED, tags=["User Management"])
def register_graduate(payload: GraduateInput, db: Session = Depends(get_db)):
    new_record = Graduate(full_name=payload.full_name, contact_email=payload.contact_email)
    db.add(new_record)
    db.commit()
    db.refresh(new_record)
    return {"message": "Successfully registered via DB Controller", "data": new_record}

@router.put("/api/users/{user_id}", tags=["User Management"])
def overwrite_graduate(user_id: int, payload: GraduateInput, db: Session = Depends(get_db)):
    match = db.query(Graduate).filter(Graduate.id == user_id).first()
    if not match:
        raise HTTPException(status_code=404, detail="Graduate record not found.")
    match.full_name = payload.full_name
    match.contact_email = payload.contact_email
    db.commit()
    db.refresh(match)
    return {"message": "Record fully updated (PUT)", "data": match}

@router.patch("/api/users/{user_id}", tags=["User Management"])
def modify_graduate(user_id: int, payload: GraduatePartialUpdate, db: Session = Depends(get_db)):
    match = db.query(Graduate).filter(Graduate.id == user_id).first()
    if not match:
        raise HTTPException(status_code=404, detail="Graduate record not found.")
    if payload.full_name is not None:
        match.full_name = payload.full_name
    if payload.contact_email is not None:
        match.contact_email = payload.contact_email
    db.commit()
    db.refresh(match)
    return {"message": "Record partially modified (PATCH)", "data": match}

@router.delete("/api/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["User Management"])
def purge_graduate(user_id: int, db: Session = Depends(get_db)):
    match = db.query(Graduate).filter(Graduate.id == user_id).first()
    if not match:
        raise HTTPException(status_code=404, detail="Graduate record not found.")
    db.delete(match)
    db.commit()
    return None


# --- WEB VIEWS (HTML Arayüzleri) ---
@router.get("/web/graduates", response_class=HTMLResponse, tags=["Web Views"])
def web_list_graduates(request: Request, db: Session = Depends(get_db)):
    graduates = db.query(Graduate).all()
    return templates.TemplateResponse("graduates.html", {"request": request, "graduates": graduates})

@router.get("/web/announcements", response_class=HTMLResponse, tags=["Web Views"])
def web_list_announcements(request: Request, db: Session = Depends(get_db)):
    announcements = db.query(Announcement).all()
    return templates.TemplateResponse("announcements.html", {"request": request, "announcements": announcements})

@router.get("/web/job-postings", response_class=HTMLResponse, tags=["Web Views", "Job Postings"])
def web_job_postings(request: Request, db: Session = Depends(get_db)):
    postings = db.query(JobPosting).all()
    return templates.TemplateResponse(
        request=request,
        name="job_postings.html",
        context={"postings": postings}
    )


# --- ANNOUNCEMENTS API (Duyurular Ödevi) ---
@router.get("/api/announcements", response_model=List[AnnouncementProfile], tags=["Announcements"])
def list_announcements(db: Session = Depends(get_db)):
    return db.query(Announcement).all()

@router.post("/api/announcements", status_code=201, tags=["Announcements"])
def create_announcement(payload: AnnouncementInput, db: Session = Depends(get_db)):
    new_announcement = Announcement(title=payload.title, content=payload.content)
    db.add(new_announcement)
    db.commit()
    db.refresh(new_announcement)
    return {"message": "Announcement created successfully", "data": new_announcement}


# --- JOB POSTINGS API (İş İlanları Operasyonları) ---
@router.get("/api/job-postings", response_model=List[JobPostingProfile], tags=["Job Postings"])
def list_job_postings(db: Session = Depends(get_db)):
    return db.query(JobPosting).all()

@router.get("/api/job-postings/{job_id}", response_model=JobPostingProfile, tags=["Job Postings"])
def fetch_job_posting(job_id: int, db: Session = Depends(get_db)):
    match = db.query(JobPosting).filter(JobPosting.id == job_id).first()
    if not match:
        raise HTTPException(status_code=404, detail="Job posting record not found.")
    return match

@router.post("/api/job-postings", status_code=status.HTTP_201_CREATED, tags=["Job Postings"])
def create_job_posting(payload: JobPostingInput, db: Session = Depends(get_db)):
    new_job = JobPosting(
        title=payload.title,
        company=payload.company,
        city=getattr(payload, "city", getattr(payload, "location", None)),
        description=payload.description
    )
    db.add(new_job)
    db.commit()
    db.refresh(new_job)
    return {"message": "İş ilanı başarıyla oluşturuldu.", "data": new_job}

@router.delete("/api/job-postings/{job_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Job Postings"])
def delete_job_posting(job_id: int, db: Session = Depends(get_db)):
    match = db.query(JobPosting).filter(JobPosting.id == job_id).first()
    if not match:
        raise HTTPException(status_code=404, detail="Job posting record not found.")
    db.delete(match)
    db.commit()
    return None


# --- APPLICATIONS API (İş Başvuruları Operasyonları) ---
@router.get("/api/applications", response_model=List[ApplicationProfile], tags=["Applications"])
def list_applications(db: Session = Depends(get_db)):
    return db.query(Application).all()

@router.get("/api/applications/{app_id}", response_model=ApplicationProfile, tags=["Applications"])
def fetch_application(app_id: int, db: Session = Depends(get_db)):
    match = db.query(Application).filter(Application.id == app_id).first()
    if not match:
        raise HTTPException(status_code=404, detail="Application record not found.")
    return match

@router.post("/api/applications", status_code=status.HTTP_201_CREATED, tags=["Applications"])
def create_application(payload: ApplicationInput, db: Session = Depends(get_db)):
    new_app = Application(
        job_posting_id=payload.job_posting_id,
        graduate_id=payload.graduate_id,
        status=payload.status
    )
    db.add(new_app)
    db.commit()
    db.refresh(new_app)
    return {"message": "Application submitted successfully", "data": new_app}

@router.delete("/api/applications/{app_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Applications"])
def delete_application(app_id: int, db: Session = Depends(get_db)):
    match = db.query(Application).filter(Application.id == app_id).first()
    if not match:
        raise HTTPException(status_code=404, detail="Application record not found.")
    db.delete(match)
    db.commit()
    return None


# --- SEED DATA (Test Verileri Ekleme) ---
@router.post("/api/seed/job-postings", status_code=status.HTTP_201_CREATED, tags=["Job Postings"])
def seed_job_postings(db: Session = Depends(get_db)):
    existing_count = db.query(JobPosting).count()
    if existing_count > 0:
        return {"message": f"Table already has {existing_count} job postings. No seed needed."}

    sample_jobs = [
        JobPosting(
            title="Junior Python Developer",
            description="En az 1 yıl FastAPI/Django deneyimli, OOP ve PostgreSQL bilen takım arkadaşı arıyoruz.",
            company="Tech Innovators A.Ş.",
            city="İstanbul (Hibrit)"
        ),
        JobPosting(
            title="Frontend Web Developer",
            description="JavaScript, HTML, CSS ve modern framework'lere hakim mezunlar aranıyor.",
            company="Digital Studio",
            city="Uzaktan (Remote)"
        ),
        JobPosting(
            title="Data Analyst",
            description="SQL, Python (Pandas/NumPy) ve veri görselleştirme araçlarında yetkin çalışma arkadaşı.",
            company="DataCorp Global",
            city="Ankara"
        )
    ]

    db.add_all(sample_jobs)
    db.commit()
    return {"message": "Job postings table successfully seeded with sample data!", "count": len(sample_jobs)}


# --- NESTED ROUTE: Belirli Bir İlana Ait Başvurular ---
@router.get("/api/job-postings/{job_id}/applications", response_model=List[ApplicationProfile], tags=["Job Postings", "Applications"])
def list_job_applications(job_id: int, db: Session = Depends(get_db)):
    applications = db.query(Application).filter(Application.job_posting_id == job_id).all()
    return applications


# --- UI WEB VIEWS (Job Postings & Applications UIs) ---
@router.get("/ui/job-postings", response_class=HTMLResponse, include_in_schema=False)
def ui_job_postings(request: Request):
    return templates.TemplateResponse("job_postings.html", {"request": request})

@router.get("/ui/applications", response_class=HTMLResponse, include_in_schema=False)
def ui_applications(request: Request):
    return templates.TemplateResponse("applications.html", {"request": request})


# --- GÖREV 2: REGISTER (Sayfa + API + Form Submit) ---
@router.get("/web/register", response_class=HTMLResponse, tags=["Auth & Web Views"])
def web_register_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="register.html",
        context={}
    )


@router.post("/web/register", response_class=HTMLResponse, tags=["Auth & Web Views"])
def web_register_submit(
    request: Request,
    full_name: str = Form(...),
    contact_email: str = Form(...),
    password: str = Form(...),
    graduation_year: str | None = Form(default=None),
    department: str | None = Form(default=None),
    db: Session = Depends(get_db)
):
    parsed_year: int | None = None
    if graduation_year and graduation_year.strip():
        try:
            parsed_year = int(graduation_year.strip())
        except ValueError:
            return templates.TemplateResponse(
                request=request,
                name="register.html",
                context={
                    "error": "Mezuniyet yılı geçerli bir sayı olmalıdır.",
                    "full_name": full_name,
                    "contact_email": contact_email,
                    "graduation_year": graduation_year,
                    "department": department
                }
            )

    clean_department = department.strip() if department and department.strip() else None

    existing = db.query(Graduate).filter(Graduate.contact_email == contact_email).first()
    if existing:
        return templates.TemplateResponse(
            request=request,
            name="register.html",
            context={
                "error": "Bu e-posta adresi ile zaten bir kayıt bulunuyor.",
                "full_name": full_name,
                "contact_email": contact_email,
                "graduation_year": graduation_year,
                "department": department
            }
        )

    new_grad = Graduate(
        full_name=full_name,
        contact_email=contact_email,
        password_hash=hash_password(password),
        role="alumni",
        graduation_year=parsed_year,
        department=clean_department
    )
    db.add(new_grad)
    db.commit()
    db.refresh(new_grad)

    return templates.TemplateResponse(
        request=request,
        name="register.html",
        context={"success": f"Kayıt başarılı ({new_grad.full_name}). Rol: {new_grad.role}."}
    )


@router.post("/api/auth/register", response_model=GraduateProfile, status_code=status.HTTP_201_CREATED, tags=["Auth"])
def api_register(payload: GraduateRegisterInput, db: Session = Depends(get_db)):
    existing = db.query(Graduate).filter(Graduate.contact_email == payload.contact_email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered.")

    new_grad = Graduate(
        full_name=payload.full_name,
        contact_email=payload.contact_email,
        password_hash=hash_password(payload.password),
        role="alumni",
        graduation_year=payload.graduation_year,
        department=payload.department
    )
    db.add(new_grad)
    db.commit()
    db.refresh(new_grad)
    return new_grad


# --- GÖREV 3: LOGIN AND LOGOUT ---
@router.get("/web/login", response_class=HTMLResponse, tags=["Auth & Web Views"])
def web_login_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={}
    )


@router.post("/web/login", response_class=HTMLResponse, tags=["Auth & Web Views"])
def web_login_submit(
    request: Request,
    contact_email: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    user = db.query(Graduate).filter(Graduate.contact_email == contact_email.strip()).first()
    if not user or not user.password_hash or not verify_password(password, user.password_hash):
        return templates.TemplateResponse(
            request=request,
            name="login.html",
            context={
                "error": "E-posta adresi veya şifre hatalı.",
                "contact_email": contact_email
            }
        )

    token = create_session_token(user_id=user.id, role=user.role)
    response = RedirectResponse(url="/web/job-postings", status_code=status.HTTP_303_SEE_OTHER)
    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=token,
        httponly=True,
        samesite="lax",
        path="/"
    )
    return response


@router.get("/web/logout", tags=["Auth & Web Views"])
def web_logout():
    response = RedirectResponse(url="/web/login", status_code=status.HTTP_303_SEE_OTHER)
    response.delete_cookie(key=SESSION_COOKIE_NAME, path="/")
    return response


@router.post("/api/auth/login", tags=["Auth"])
def api_login(
    response: Response,
    contact_email: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    user = db.query(Graduate).filter(Graduate.contact_email == contact_email.strip()).first()
    if not user or not user.password_hash or not verify_password(password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password.")

    token = create_session_token(user_id=user.id, role=user.role)
    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=token,
        httponly=True,
        samesite="lax",
        path="/"
    )
    return {
        "message": "Login successful",
        "user": {
            "id": user.id,
            "full_name": user.full_name,
            "contact_email": user.contact_email,
            "role": user.role
        },
        "token": token
    }


@router.post("/api/auth/logout", tags=["Auth"])
def api_logout(response: Response):
    response.delete_cookie(key=SESSION_COOKIE_NAME, path="/")
    return {"message": "Logged out successfully"}

# --- GÖREV 5: ADMIN PANEL ---
def _get_db_admin_user(request: Request, db: Session):
    session_user = getattr(request.state, "user", None)
    if not session_user:
        return None
    db_user = db.query(Graduate).filter(Graduate.id == session_user["user_id"]).first()
    if not db_user or db_user.role != "admin":
        return None
    return db_user


@router.get("/web/admin", response_class=HTMLResponse, tags=["Admin & Web Views"])
def web_admin_panel(request: Request, db: Session = Depends(get_db)):
    admin_user = _get_db_admin_user(request, db)
    if not admin_user:
        return RedirectResponse(url="/web/login", status_code=status.HTTP_303_SEE_OTHER)

    graduates = db.query(Graduate).all()
    postings = db.query(JobPosting).all()
    announcements = db.query(Announcement).all()
    return templates.TemplateResponse(
        request=request,
        name="admin.html",
        context={
            "request": request,
            "current_user": admin_user,
            "graduates": graduates,
            "postings": postings,
            "announcements": announcements,
        }
    )


@router.post("/web/admin/job-postings", tags=["Admin & Web Views"])
def web_admin_create_job(
    request: Request,
    title: str = Form(...),
    company: str = Form(...),
    city: str | None = Form(default=None),
    description: str | None = Form(default=None),
    db: Session = Depends(get_db)
):
    if not _get_db_admin_user(request, db):
        raise HTTPException(status_code=403, detail="Admin yetkisi gerekli.")

    new_job = JobPosting(
        title=title.strip(),
        company=company.strip(),
        city=city.strip() if city and city.strip() else None,
        description=description.strip() if description and description.strip() else None,
    )
    db.add(new_job)
    db.commit()
    return RedirectResponse(url="/web/admin", status_code=status.HTTP_303_SEE_OTHER)


@router.post("/web/admin/job-postings/{job_id}/delete", tags=["Admin & Web Views"])
def web_admin_delete_job(job_id: int, request: Request, db: Session = Depends(get_db)):
    if not _get_db_admin_user(request, db):
        raise HTTPException(status_code=403, detail="Admin yetkisi gerekli.")

    job = db.query(JobPosting).filter(JobPosting.id == job_id).first()
    if job:
        db.delete(job)
        db.commit()
    return RedirectResponse(url="/web/admin", status_code=status.HTTP_303_SEE_OTHER)


@router.post("/web/admin/users/{user_id}/role", tags=["Admin & Web Views"])
def web_admin_toggle_role(user_id: int, request: Request, db: Session = Depends(get_db)):
    if not _get_db_admin_user(request, db):
        raise HTTPException(status_code=403, detail="Admin yetkisi gerekli.")

    target = db.query(Graduate).filter(Graduate.id == user_id).first()
    if target:
        target.role = "alumni" if target.role == "admin" else "admin"
        db.commit()
    return RedirectResponse(url="/web/admin", status_code=status.HTTP_303_SEE_OTHER)

def get_template_user(request: Request, db: Session):
    session_user = getattr(request.state, "user", None)
    if not session_user:
        return None
    return db.query(Graduate).filter(Graduate.id == session_user["user_id"]).first()

@router.get("/web/job-postings", response_class=HTMLResponse, tags=["Web Views", "Job Postings"])
def web_job_postings(request: Request, db: Session = Depends(get_db)):
    postings = db.query(JobPosting).all()
    current_user = get_template_user(request, db)
    return templates.TemplateResponse(
        request=request,
        name="job_postings.html",
        context={"postings": postings, "current_user": current_user}
    )



# --- GÖREV 7: USER-SPECIFIC PAGE (/web/my-page) ---
@router.get("/web/my-page", response_class=HTMLResponse, tags=["Web Views"])
def web_my_page(request: Request, db: Session = Depends(get_db)):
    current_user = get_template_user(request, db)
    if not current_user:
        return RedirectResponse(url="/web/login", status_code=status.HTTP_303_SEE_OTHER)

    user_applications = db.query(Application).filter(Application.graduate_id == current_user.id).all()
    return templates.TemplateResponse(
        request=request,
        name="my_page.html",
        context={
            "request": request,
            "current_user": current_user,
            "applications": user_applications,
        }
    )


@router.post("/web/my-page", response_class=HTMLResponse, tags=["Web Views"])
def web_my_page_update(
    request: Request,
    full_name: str = Form(...),
    graduation_year: str | None = Form(default=None),
    department: str | None = Form(default=None),
    db: Session = Depends(get_db)
):
    current_user = get_template_user(request, db)
    if not current_user:
        return RedirectResponse(url="/web/login", status_code=status.HTTP_303_SEE_OTHER)

    parsed_year: int | None = None
    if graduation_year and graduation_year.strip():
        try:
            parsed_year = int(graduation_year.strip())
        except ValueError:
            user_applications = db.query(Application).filter(Application.graduate_id == current_user.id).all()
            return templates.TemplateResponse(
                request=request,
                name="my_page.html",
                context={
                    "request": request,
                    "current_user": current_user,
                    "applications": user_applications,
                    "error": "Mezuniyet yılı geçerli bir sayı olmalıdır.",
                }
            )

    current_user.full_name = full_name.strip()
    current_user.graduation_year = parsed_year
    current_user.department = department.strip() if department and department.strip() else None
    db.commit()
    db.refresh(current_user)

    user_applications = db.query(Application).filter(Application.graduate_id == current_user.id).all()
    return templates.TemplateResponse(
        request=request,
        name="my_page.html",
        context={
            "request": request,
            "current_user": current_user,
            "applications": user_applications,
            "success": "Profil bilgileriniz güncellendi.",
        }
    )



@router.post("/web/admin/send-test-mail", response_class=HTMLResponse, tags=["Web Views"])
def web_admin_send_test_mail(
    request: Request,
    to_email: str = Form(...),
    db: Session = Depends(get_db),
):
    current_user = get_template_user(request, db)
    if not current_user or current_user.role != "admin":
        return RedirectResponse(url="/web/login", status_code=status.HTTP_303_SEE_OTHER)

    try:
        send_test_mail(to_email=to_email.strip())
        mail_success = f"Test maili {to_email.strip()} adresine gönderildi."
        mail_error = None
    except Exception as exc:
        mail_success = None
        mail_error = f"Mail gönderilemedi: {exc}"

    return templates.TemplateResponse(
        request=request,
        name="admin.html",
        context={
            "request": request,
            "current_user": current_user,
            "mail_success": mail_success,
            "mail_error": mail_error,
        },
    )

@router.post("/web/admin/send-test-mail", response_class=HTMLResponse, tags=["Web Views"])
def web_admin_send_test_mail(
    request: Request,
    to_email: str = Form(...),
    db: Session = Depends(get_db),
):
    current_user = get_template_user(request, db)
    if not current_user or current_user.role != "admin":
        return RedirectResponse(url="/web/login", status_code=status.HTTP_303_SEE_OTHER)

    postings = db.query(JobPosting).all()
    graduates = db.query(Graduate).all()

    try:
        send_test_mail(to_email=to_email.strip())
        mail_success = f"Test maili {to_email.strip()} adresine gönderildi."
        mail_error = None
    except Exception as exc:
        mail_success = None
        mail_error = f"Mail gönderilemedi: {exc}"

    return templates.TemplateResponse(
        request=request,
        name="admin.html",
        context={
            "request": request,
            "current_user": current_user,
            "postings": postings,
            "graduates": graduates,
            "mail_success": mail_success,
            "mail_error": mail_error,
        },
    )

import secrets


@router.post("/api/mail/register-notify", tags=["Mail"])
def api_register_notify(
    to_email: str,
    full_name: str,
):
    send_welcome_mail(to_email=to_email.strip(), full_name=full_name.strip())
    return {"status": "ok", "message": "Hoş geldin maili gönderildi."}


@router.post("/api/mail/reset-password", tags=["Mail"])
def api_reset_password_mail(
    to_email: str,
):
    reset_token = secrets.token_urlsafe(8)
    send_password_reset_mail(to_email=to_email.strip(), reset_token=reset_token)
    return {"status": "ok", "message": "Şifre sıfırlama maili gönderildi.", "token": reset_token}


@router.get("/api/external/exchange-rate", tags=["External Services"])
def api_get_exchange_rate(base: str = "USD", target: str = "TRY"):
    return get_exchange_rate(base=base, target=target)