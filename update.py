import re

with open('backend/main.py', 'r', encoding='utf-8') as f:
    text = f.read()

# Update 1: register
text = text.replace(
    'def register(email: str = Form(...), password: str = Form(...), name: str = Form(...), role: str = Form(...), db: Session = Depends(database.get_db)):',
    'def register(email: str = Form(...), password: str = Form(...), name: str = Form(...), role: str = Form(...), company_proof: str = Form(""), db: Session = Depends(database.get_db)):'
)

text = text.replace(
    'new_user = models.User(email=email, hashed_password=hashed_password, name=name, role=role, company_status=company_status)\n    db.add(new_user)',
    'new_user = models.User(email=email, hashed_password=hashed_password, name=name, role=role, company_status=company_status, company_proof=company_proof)\n    db.add(new_user)'
)

# Replace \r\n explicitly in case it fails
text = text.replace(
    'new_user = models.User(email=email, hashed_password=hashed_password, name=name, role=role, company_status=company_status)\r\n    db.add(new_user)',
    'new_user = models.User(email=email, hashed_password=hashed_password, name=name, role=role, company_status=company_status, company_proof=company_proof)\r\n    db.add(new_user)'
)


# Update 2: register_google
text = text.replace(
    'def register_google(email: str = Form(...), name: str = Form(...), role: str = Form(...), db: Session = Depends(database.get_db)):',
    'def register_google(email: str = Form(...), name: str = Form(...), role: str = Form(...), company_proof: str = Form(""), db: Session = Depends(database.get_db)):'
)

# Update 3: verify_recruiter email
text = text.replace(
    'db.commit()\n    return {"msg": "Recruiter verified successfully"}',
    'db.commit()\n    email_service.send_recruiter_verification_email(user.email, user.name)\n    return {"msg": "Recruiter verified successfully"}'
)

text = text.replace(
    'db.commit()\r\n    return {"msg": "Recruiter verified successfully"}',
    'db.commit()\r\n    email_service.send_recruiter_verification_email(user.email, user.name)\r\n    return {"msg": "Recruiter verified successfully"}'
)

with open('backend/main.py', 'w', encoding='utf-8') as f:
    f.write(text)
