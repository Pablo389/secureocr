import re

DATE_DDMMYYYY = re.compile(r"\b(\d{2}/\d{2}/\d{4})\b")
DATE_DDMMM = re.compile(r"\b(\d{2}/[A-Z]{3})\b")

ACCOUNT_NUMBER = re.compile(r"\b\d{8,14}\b")
CLIENT_ID = re.compile(r"\b[A-Z0-9]{6,12}\b")
RFC = re.compile(r"\b[A-ZÑ&]{3,4}\d{6}[A-Z0-9]{3}\b")
CLABE = re.compile(r"\b\d{18}\b")

AMOUNT = re.compile(r"\b\d{1,3}(?:,\d{3})*\.\d{2}\b")

KEY_PERIOD = re.compile(r"\bDEL\s+(\d{2}/\d{2}/\d{4})\s+AL\s+(\d{2}/\d{2}/\d{4})\b")
KEY_CUT_DATE = re.compile(r"\bFECHA DE CORTE\b")
KEY_ACCOUNT = re.compile(r"\bNO\.?\s*DE\s*CUENTA\b")
KEY_CLIENT = re.compile(r"\bNO\.?\s*DE\s*CLIENTE\b")
KEY_CLABE = re.compile(r"\bCLABE\b")
KEY_RFC = re.compile(r"\bR\.?F\.?C\b")
KEY_CURRENCY = re.compile(r"\bMONEDA NACIONAL\b")
KEY_BALANCE_OPEN = re.compile(r"\bSALDO ANTERIOR\b")
KEY_BALANCE_CLOSE = re.compile(r"\bSALDO FINAL\b")
KEY_AVG_BALANCE = re.compile(r"\bSALDO PROMEDIO\b")
KEY_CREDITS = re.compile(r"\bDEPOSITOS\s*/\s*ABONOS\b|\bABONOS\b")
KEY_DEBITS = re.compile(r"\bRETIROS\s*/\s*CARGOS\b|\bCARGOS\b")
KEY_TRANSACTIONS = re.compile(r"\bDETALLE DE MOVIMIENTOS\b")
