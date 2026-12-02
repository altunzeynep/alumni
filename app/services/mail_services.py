from app.provider.mailtrap_provider import send_smtp_email


def send_test_mail(to_email: str) -> None:
    subject = "Alumni Portal - Mailtrap Test Maili"
    body = (
        "Merhaba,\n\n"
        "Bu mesaj Alumni Portal Admin Paneli üzerinden Mailtrap entegrasyonunu test etmek için gönderilmiştir."
    )
    send_smtp_email(to_email=to_email, subject=subject, body=body)


def send_welcome_mail(to_email: str, full_name: str) -> None:
    subject = "Alumni Portal'a Hoş Geldiniz"
    body = (
        f"Merhaba {full_name},\n\n"
        "Alumni Portal kaydınız başarıyla oluşturuldu."
    )
    send_smtp_email(to_email=to_email, subject=subject, body=body)


def send_password_reset_mail(to_email: str, reset_token: str) -> None:
    subject = "Alumni Portal - Şifre Sıfırlama"
    body = (
        "Merhaba,\n\n"
        "Şifrenizi sıfırlamak için aşağıdaki kodu/bağlantı bilgisini kullanabilirsiniz:\n"
        f"{reset_token}"
    )
    send_smtp_email(to_email=to_email, subject=subject, body=body)


    from app.provider.mailtrap_provider import send_smtp_email


def send_welcome_mail(to_email: str, full_name: str) -> None:
    subject = "Alumni Portal - Kaydınız Tamamlandı"
    body = (
        f"Merhaba {full_name},\n\n"
        "Alumni Portal'a hoş geldiniz! Hesabınız başarıyla oluşturuldu.\n"
    )
    send_smtp_email(to_email=to_email, subject=subject, body=body)


def send_password_reset_mail(to_email: str, reset_token: str) -> None:
    subject = "Alumni Portal - Şifre Sıfırlama"
    body = (
        "Merhaba,\n\n"
        "Şifrenizi sıfırlamak için kullanabileceğiniz kod:\n"
        f"{reset_token}\n\n"
        "Bu isteği siz yapmadıysanız bu e-postayı dikkate almayabilirsiniz.\n"
    )
    send_smtp_email(to_email=to_email, subject=subject, body=body)