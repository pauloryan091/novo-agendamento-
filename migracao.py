import sqlite3, os
BASE = os.path.dirname(__file__)
DB = os.path.join(BASE,'banco.db')
SCHEMA = os.path.join(BASE,'schema.sql')
def run():
    conn = sqlite3.connect(DB)
    conn.executescript(open(SCHEMA,'r',encoding='utf-8').read())
    conn.commit()
    conn.close()
    print('Migração concluída — banco.db criado/atualizado.')
if __name__ == '__main__':
    run()
