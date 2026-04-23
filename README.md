# Wired Data Pipeline with Apache Airflow

## Deskripsi Proyek

Proyek ini bertujuan untuk membangun pipeline ETL (Extract, Transform, Load) menggunakan Apache Airflow untuk mengambil data artikel dari API, membersihkan data, dan menyimpannya ke dalam database PostgreSQL.

Data diambil dari endpoint API lokal yang menyediakan artikel dari Wired.

---

## Arsitektur Pipeline

Pipeline terdiri dari tiga tahap utama:

1. **Extract**
   Mengambil data dari API:
   `http://localhost:8000/articles`

2. **Transform**
   Membersihkan data dengan menghapus kata "By" dari nama author.

3. **Load**
   Menyimpan data ke dalam database PostgreSQL.

---

## Struktur Data

Atribut data yang digunakan:

* `title` : Judul artikel
* `url` : Link artikel
* `description` : Deskripsi singkat
* `author` : Nama penulis (sudah dibersihkan dari "By")
* `scraped_at` : Waktu pengambilan data

---

## Teknologi yang Digunakan

* Apache Airflow
* Python
* PostgreSQL
* Docker
* Requests
* Psycopg2

---

## Setup Database

```sql
CREATE DATABASE wired_db;

CREATE TABLE wired_articles (
    id SERIAL PRIMARY KEY,
    title TEXT,
    url TEXT,
    description TEXT,
    author TEXT,
    scraped_at TIMESTAMP
);
```

---

## Alur DAG

Pipeline Airflow terdiri dari tiga task:

extract_task → transform_task → load_task

---

## Cara Menjalankan

### 1. Menjalankan API

Pastikan API berjalan pada:
http://localhost:8000/articles

---

### 2. Menjalankan Airflow dengan Docker

```bash
docker-compose up -d
```

---

### 3. Akses Airflow UI

http://localhost:8086

---

### 4. Menjalankan DAG

* Pilih DAG: `wired_pipeline_final`
* Klik tombol "Trigger DAG"

---

## Query SQL

### 1. Menampilkan judul artikel dan author

```sql
SELECT title, author
FROM wired_articles;
```

---

### 2. Menampilkan 3 author dengan jumlah artikel terbanyak

```sql
SELECT 
    author,
    COUNT(*) AS total_artikel
FROM wired_articles
GROUP BY author
ORDER BY total_artikel DESC
LIMIT 3;
```

---

### 3. Mencari artikel dengan keyword tertentu

```sql
SELECT *
FROM wired_articles
WHERE
    title ILIKE '%AI%' OR
    description ILIKE '%AI%' OR
    title ILIKE '%Climate%' OR
    description ILIKE '%Climate%' OR
    title ILIKE '%Security%' OR
    description ILIKE '%Security%';
```

---

## Hasil

* Data berhasil diambil dari API
* Data berhasil dibersihkan pada tahap transformasi
* Data berhasil disimpan ke database PostgreSQL
* Query analisis dapat dijalankan dengan baik

---

## Kesimpulan

Pipeline ETL berhasil diimplementasikan menggunakan Apache Airflow. Proses extract, transform, dan load berjalan dengan baik serta data dapat digunakan untuk analisis lebih lanjut.

---

## Author

Dhea Meidiyana Windawati
