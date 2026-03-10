from datetime import date

def normalize_addresses(value: str) -> str:
    """
    Возвращает значение, в котором адрес приведен к нижнему регистру и очищен от пробелов по краям.
    """
    return value.strip().lower()


def add_short_body(email: dict) -> dict:
    """
    Возвращает email с новым ключом email["short_body"] —
    первые 10 символов тела письма + "...".
    """
    email["short_body"] = email["body"][:10] + "..."
    return email


def clean_body_text(body: str) -> str:
    """
    Заменяет табы и переводы строк на пробелы, удаляет лишние пробелы (двойные, в начале/конце).
    """
    body = body.replace("\t", " ").replace("\n", " ")
    body = " ".join(body.split())          # убирает множественные пробелы
    return body.strip()


def build_sent_text(email: dict) -> str:
    """
    Формирует текст письма в формате:
    Кому: {to}, от {from}
    Тема: {subject}, дата {date}
    {clean_body}
    """

    return f"""Кому:{email["recipient"]} , от {email["masked_sender"]}
    Тема: {email["subject"]}, дата {email["date"]}
    {email["short_body"]}"""


def check_empty_fields(subject: str, body: str) -> tuple[bool, bool]:
    """
    Возвращает кортеж (is_subject_empty, is_body_empty).
    True, если поле пустое.
    """
    is_subject_empty = (subject.strip() == "")
    is_body_empty = (body.strip() == "")
    # убраны лишние скобки
    return is_subject_empty, is_body_empty


def mask_sender_email(login: str, domain: str) -> str:
    """
    Возвращает маску email: первые 2 символа логина + "***@" + домен.
    """
    # убрана лишняя проверка длины, login[:2] работает корректно для любой строки
    # переименовано login_part вместо prefix
    login_part = login[:2]
    return f"{login_part}***@{domain}"


# тестовые данные (оставлены без изменений)
test_emails = [
    "user@gmail.com",
    "admin@company.ru",
    "test_123@service.net",
    "Example.User@domain.com",
    "default@study.com",
    " hello@corp.ru  ",
    "user@site.NET",
    "user@domain.coM",
    "user.name@domain.ru",
    "user.gmail.com",
    "user@domain",
    "user@domain.org",
    "@mail.ru",
    "name@.com",
    "name@domain.comm",
    "",
    "   ",
]


def get_correct_email(email_list: list[str]) -> list[str]:
    """
    Возвращает список корректных email (нормализованных).
    Корректным считается email, содержащий ровно один '@', непустые логин и домен,
    домен должен состоять из непустых частей (разделитель точка) и оканчиваться
    на .ru, .com или .net.
    """
    correct_email = []
    allowed_domains = ('.ru', '.com', '.net')  # .org исключён

    for email in email_list:
        email_clean = email.strip().lower()
        if email_clean.count('@') != 1:
            continue
        login, domain = email_clean.split('@')
        if not login or not domain:
            continue

        # Проверка, что все части домена не пустые (например, .com не подходит)
        parts = domain.split('.')
        if any(part == '' for part in parts):
            continue

        if not domain.endswith(allowed_domains):
            continue

        correct_email.append(email_clean)

    return correct_email


def create_email(sender: str, recipient: str, subject: str, body: str) -> dict:
    """
    Создает словарь email с базовыми полями:
    'sender', 'recipient', 'subject', 'body'
    """
    return {"sender": sender, "recipient": recipient, "subject": subject, "body": body}


def add_send_date(email: dict) -> dict:
    """
    Возвращает email с добавленным ключом email["date"] — текущая дата в формате YYYY-MM-DD.
    """
    # исправлено: используем date.today() для получения текущей даты
    email["date"] = date.today().strftime("%Y-%m-%d")
    return email


def extract_login_domain(address: str) -> tuple[str, str]:
    """
    Возвращает логин и домен отправителя.
    Пример: "user@mail.ru" -> ("user", "mail.ru")
    """
    login, domain = address.split("@")
    return login, domain


def sender_email(recipient_list: list[str], subject: str, message: str, *, sender="default@study.com",
                 emails_list=None) -> list[dict]:
    """
    Формирует список писем для рассылки.
    Возвращает список словарей с полной информацией о каждом письме.
    """
    # если передан внешний список, используем его, иначе создаём новый
    result = [] if emails_list is None else emails_list

    # пустой список получателей → сразу возвращаем пустой результат
    if not recipient_list:
        return result

    # получаем список корректных адресов получателей
    correct_recipient_emails = get_correct_email(recipient_list)
    # получаем нормализованный адрес отправителя, если он корректен
    normalized_sender_list = get_correct_email([sender])
    if not normalized_sender_list or not correct_recipient_emails:
        return result
    normalized_sender = normalized_sender_list[0]

    # удаляем дубликаты получателей и исключаем самого отправителя
    unique_recipients = list(set(correct_recipient_emails))
    if normalized_sender in unique_recipients:
        unique_recipients.remove(normalized_sender)
    cleaned_recipients_list = unique_recipients

    # очищаем тему и тело письма
    cleaned_subject_text = clean_body_text(subject)
    cleaned_message_text = clean_body_text(message)

    # для каждого получателя формируем письмо
    for recipient in cleaned_recipients_list:
        email = create_email(
            normalized_sender,
            recipient,
            cleaned_subject_text,
            cleaned_message_text
        )

        add_send_date(email)
        login, domain = extract_login_domain(normalized_sender)
        email["masked_sender"] = mask_sender_email(login, domain)

        add_short_body(email)
        email["sent_text"] = build_sent_text(email)

        result.append(email)

    return result