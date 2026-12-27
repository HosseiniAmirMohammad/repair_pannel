# پنل سفارش‌های تعمیرگاه موبایل

## نصب و اجرا

از ریشهٔ پروژه دستورات زیر را اجرا کنید:

```powershell
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

سپس صفحهٔ `http://127.0.0.1:8000/` را باز کنید.

## کاربرهای نمونه

برای ایجاد داده‌ها و کاربران نمونه اجرا کنید:

```powershell
python manage.py data
```

کاربران ایجادشده:

- نام‌کاربری: `tehranpars` — رمز عبور: `test12345`
- نام‌کاربری: `shiraz` — رمز عبور: `test12345`

هر کاربر فقط سفارش‌های تعمیرگاه خودش را می‌بیند.

## اجرای تست‌ها

```powershell
python manage.py test
```

برای بررسی ایجاد migrationهای نامطابق هم می‌توانید اجرا کنید:

```powershell
python manage.py makemigrations --check --dry-run
```

## کارهای مانده

- نمایش تاریخ‌ها به‌صورت شمسی با قالب فارسی.
- جداسازی تنظیمات production از توسعه: استفاده از کلید امن، `DEBUG=False` و مقدارهای مشخص برای `ALLOWED_HOSTS`.
