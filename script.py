from django.db import connection

with connection.cursor() as cursor:
    cursor.execute("DROP TABLE otmApp_otm;")
    cursor.execute("DROP TABLE otmApp_tareaotm;")
    cursor.execute("DROP TABLE otmApp_materialotm;")
    cursor.execute("DROP TABLE otmApp_comentariootm;")
