from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime
import requests
import psycopg2


# =========================
# 1. EXTRACT
# =========================
def extract():
    print("=== EXTRACT START ===")

    url = "http://host.docker.internal:8000/articles"
    response = requests.get(url)

    data = response.json().get("articles", [])

    print(f"JUMLAH DATA: {len(data)}")

    if not data:
        raise Exception("❌ DATA KOSONG DARI API")

    return data


# =========================
# 2. TRANSFORM
# =========================
def transform(**context):
    print("=== TRANSFORM START ===")

    articles = context['ti'].xcom_pull(task_ids='extract_task')

    if not articles:
        raise Exception("❌ DATA DARI EXTRACT KOSONG")

    cleaned = []
    for a in articles:
        author_clean = a['author'].replace("By", "").strip()

        cleaned.append({
            "title": a['title'],
            "url": a['url'],
            "description": a['description'],
            "author": author_clean,
            "scraped_at": a['scraped_at']
        })

    print(f"DATA SETELAH TRANSFORM: {len(cleaned)}")

    return cleaned


# =========================
# 3. LOAD
# =========================
def load(**context):
    print("=== LOAD START ===")

    articles = context['ti'].xcom_pull(task_ids='transform_task')

    if not articles:
        raise Exception("❌ DATA DARI TRANSFORM KOSONG")

    print(f"JUMLAH DATA MASUK LOAD: {len(articles)}")

    try:
        conn = psycopg2.connect(
            host="host.docker.internal",   # ✅ penting
            database="wired_db",
            user="postgres",
            password="031205"
        )
        print("✅ CONNECT DB BERHASIL")

    except Exception as e:
        print("❌ GAGAL CONNECT DB:", e)
        raise e

    cur = conn.cursor()

    for a in articles:
        try:
            print("INSERT:", a['title'])

            scraped_time = datetime.fromisoformat(a['scraped_at'])

            cur.execute("""
                INSERT INTO wired_articles (title, url, description, author, scraped_at)
                VALUES (%s, %s, %s, %s, %s)
            """, (
                a['title'],
                a['url'],
                a['description'],
                a['author'],
                scraped_time
            ))

        except Exception as e:
            print("❌ ERROR INSERT:", e)
            raise e

    conn.commit()
    cur.close()
    conn.close()

    print("✅ LOAD SELESAI")


# =========================
# DAG CONFIG
# =========================
with DAG(
    dag_id='wired_pipeline_final',
    start_date=datetime(2024, 1, 1),
    schedule_interval=None,
    catchup=False
) as dag:

    extract_task = PythonOperator(
        task_id='extract_task',
        python_callable=extract
    )

    transform_task = PythonOperator(
        task_id='transform_task',
        python_callable=transform
    )

    load_task = PythonOperator(
        task_id='load_task',
        python_callable=load
    )

    extract_task >> transform_task >> load_task