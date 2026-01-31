import psycopg2

def connect_to_postgresql():
    """PostgreSQL 데이터베이스에 연결하고 버전을 출력합니다."""
    conn = None
    try:
        # 연결 정보 (자신의 환경에 맞게 수정)
        conn = psycopg2.connect(
            dbname="spdb",
            user="sp",
            password="sp_password",
            host="192.168.0.102",
            port="5432"
        )

        # 커서 생성
        cur = conn.cursor()

        # 쿼리 실행
        print('PostgreSQL 데이터베이스 버전을 확인합니다:')
        cur.execute('SELECT version()')

        # 결과 가져오기
        db_version = cur.fetchone()
        print(db_version)

        # 커서 닫기
        cur.close()
    except (Exception, psycopg2.DatabaseError) as error:
        print(error)
    finally:
        if conn is not None:
            conn.close()
            print('데이터베이스 연결이 닫혔습니다.')

if __name__ == '__main__':
    connect_to_postgresql()