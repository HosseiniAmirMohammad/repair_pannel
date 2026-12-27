# انتشار روی PythonAnywhere

دامنهٔ وب رایگان این پروژه:

```text
USERNAME.pythonanywhere.com
```

به جای `USERNAME` نام حساب PythonAnywhere خود را قرار دهید.

## نصب و اجرا در کنسول Bash

در تب **Consoles** یک Bash console باز کنید:

```bash
cd ~
git clone REPOSITORY_URL repair
cd repair

python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

python manage.py migrate
python manage.py collectstatic --noinput
python manage.py data
```

`REPOSITORY_URL` را با نشانی مخزن خود جایگزین کنید.

برای deploymentهای بعدی بدون پاک کردن دیتابیس:

```bash
cd ~/repair
source .venv/bin/activate
git pull
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
```

## کلید امنیتی و Debug

یک کلید امن به‌صورت زیر تولید کنید:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

کلید تولیدشده را فقط در تنظیمات محیطی و فایل WSGI قرار دهید. برای production باید `DJANGO_DEBUG=False` و `DJANGO_SECRET_KEY=<کلید امن>` تنظیم شود.

هرگز کلید واقعی، رمز عبور یا دادهٔ محرمانه را در Git یا این مستند قرار ندهید.

برای محدود کردن دامنه‌ها در production هم می‌توانید متغیرهای زیر را در محیط وب‌اپ تنظیم کنید:

```text
DJANGO_ALLOWED_HOSTS=amirhosseini.pythonanywhere.com
DJANGO_CSRF_TRUSTED_ORIGINS=https://amirhosseini.pythonanywhere.com
DJANGO_SECURE_SSL_REDIRECT=True
```

اگر پروژه ایمیل ارسال می‌کند، تنظیمات SMTP را هم در environment وب‌اپ ثبت کنید:

```text
DJANGO_EMAIL_HOST=smtp.example.com
DJANGO_EMAIL_PORT=587
DJANGO_EMAIL_HOST_USER=<نام‌کاربری SMTP>
DJANGO_EMAIL_HOST_PASSWORD=<رمز SMTP>
DJANGO_EMAIL_USE_TLS=True
DJANGO_EMAIL_USE_SSL=False
```

## تنظیم تب Web

در تب **Web**:

1. یک وب‌اپ جدید با Manual configuration و Python 3.13 بسازید.
2. Virtualenv را روی این مسیر تنظیم کنید:

   ```text
   /home/USERNAME/repair/.venv
   ```

3. مسیر کد پروژه را روی این مسیر تنظیم کنید:

   ```text
   /home/USERNAME/repair
   ```

4. فایل WSGI پروژه را به شکل زیر تنظیم کنید:

```python
import os
import sys

project_home = "/home/USERNAME/repair"
if project_home not in sys.path:
    sys.path.insert(0, project_home)

os.environ["DJANGO_SETTINGS_MODULE"] = "config.settings"
os.environ["DJANGO_DEBUG"] = "False"
os.environ.setdefault("DJANGO_SECRET_KEY", "<کلید امن تولیدشده>")

from django.core.wsgi import get_wsgi_application

application = get_wsgi_application()
```

`USERNAME` و `<کلید امن تولیدشده>` را با مقدارهای حساب و کلید خود جایگزین کنید. این مقدار جایگزین را در مخزن ثبت نکنید.

در بخش **Static files** تب Web:

```text
URL: /static/
Directory: /home/USERNAME/repair/staticfiles
```

بعد از تغییر تنظیمات یا فایل WSGI، دکمهٔ **Reload** را بزنید.

## سازگاری پایتون

نسخهٔ `Django==6.1.4` حداقل Python 3.12 را می‌خواهد و با Python 3.13 سازگار است. بقیهٔ بسته‌های `requirements.txt` نیز با Python 3.13 سازگار‌اند.

## رمزهای کاربرهای نمونه

فرمان `python manage.py data` کاربران زیر را می‌سازد:

- `tehranpars`
- `shiraz`

رمزهای این حساب‌ها برای محیط توسعه هستند. بلافاصله بعد از اجرای `data` روی production، رمز هر دو کاربر را از طریق Django admin یا Django shell عوض کنید.
