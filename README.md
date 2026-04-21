# 📰 Graph Tabanlı Haber Takip ve Analiz Sistemi

Bu proje; farklı kaynaklardan (Twitter, RSS) elde edilen haber verilerini analiz edebilen, doğal dil işleme (NLP) ile anlamsal bağlar kurabilen ve çok modelli (Multi-model) graf veri tabanı üzerinden ilişkisel sorgular sunan  bir sistemdir.

## ⚙️ Sistem Mimarisi ve Kullanılan Teknolojiler

- **Veri Tabanı:** ArangoDB (Graph & Document tabanlı modelleme)
- **Veri Toplama ve NLP:** Python (Scikit-learn, Feedparser, python-arango)
- **Arka Uç (Backend) API:** Node.js, NestJS, TypeScript
- **Sunum Katmanı:** GraphQL (Apollo Server)
- **Orkestrasyon:** Docker & Docker Compose

---

## 🚀 Kurulum ve Çalıştırma

Projenin altyapısı Docker ile izole edilmiştir. Sistemi ayağa kaldırmak ve test verileriyle doldurmak için aşağıdaki adımların sırasıyla izlenmesi gerekmektedir. Dış API bağımlılığını ortadan kaldırmak amacıyla Twitter verileri için rastgele (mock) veri üreticiler sisteme entegre edilmiştir.

### 1. Sistemi Ayağa Kaldırma

Terminal üzerinden proje kök dizinine gidilerek Docker konteynerleri başlatılır:

```bash
docker-compose up --build -d
```

Bu işlem sonucunda ArangoDB (`localhost:8529`) ve NestJS GraphQL API (`localhost:3000`) ayağa kalkacaktır.

### 2. Veritabanını Doldurma ve Graf İlişkilerini Kurma

Boş veritabanına tabloların açılması, haberlerin çekilmesi ve NLP algoritmalarıyla haberler arası ilişkilerin (Edge) kurulması için Python betikleri sırasıyla çalıştırılır:

```bash
cd data_ingestion
pip install -r requirements.txt

# 1. Gerçek RSS haberlerinin çekilmesi
python rss_ingestion.py

# 2. Örnek Tweet verilerinin üretilmesi
python twitter_ingestion.py

# 3. NLP ile anlamsal bağların (RELATED_TO) ve diğer graf ilişkilerinin kurulması
python graph_builder.py
```

---

## 📊 API Uç Noktaları ve Örnek Sorgular

Sistem başarıyla kurulduktan sonra tarayıcı üzerinden `http://localhost:3000/graphql` adresine gidilerek Apollo Playground arayüzünden aşağıdaki sorgular test edilebilir.

### 1. En Son eklenen Haberleri Listeleme (`getAllNews`)

Veritabanındaki haberlerin temel bilgilerini getirir.

```graphql
query {
  getAllNews {
    title
    source
    author
  }
}
```

### 2. Yazar Aktivite Analizi (`getAuthorActivity`)

Belirli bir yazarın hangi platformlarda aktif olduğunu analiz eder.

```graphql
query {
  getAuthorActivity(authorName: "Mehmet Ali Kalender") {
    Yazar
    Aktif_Platform
    Yayinlanan_Haber_Sayisi
  }
}
```

### 3. Viral Yayılım Oranı Analizi (`getViralNews`)

Belirli bir kaynaktan çıkan haberlerin graf üzerindeki anlamsal bağları (`RELATED_TO`) kullanılarak diğer platformlarda ne oranda tekrar edildiğini hesaplar.

```graphql
query {
  getViralNews(sourceName: "TRT Haber") {
    Orjinal_Haber
    Kaynak_Icerigi
    Farkli_Medyada_Tekrar_Edilme_Sayisi
  }
}
```
