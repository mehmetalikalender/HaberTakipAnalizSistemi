import feedparser #Haber kaynaklarının akışını okumak için
import hashlib #haber yazar ve katnak için benzersi ID ler üretmek için
from arango import ArangoClient # ArangoDB bağlantısı
import os

def generate_safe_key(text): #ArangoDB de key alanı benzersiz olmalı, verilen metni benzersiz hashe e çeviriyor
    return hashlib.md5(text.encode('utf-8')).hexdigest()

#Veritabanı baglantisi
# Çevresel değişkenleri 
ARANGO_URL = os.getenv("ARANGO_URL", "http://localhost:8529")
ARANGO_USER = os.getenv("ARANGO_USER", "root")
ARANGO_PASS = os.getenv("ARANGO_PASS", "password_ArangoDB")
ARANGO_DB_NAME = os.getenv("ARANGO_DB_NAME", "HaberTakipDB")

client = ArangoClient(hosts=ARANGO_URL)

# Varsayılan _system veritabanına bağlanıp kendi veritabanımız var mı kontrol ediyoruz
sys_db = client.db('_system', username=ARANGO_USER, password=ARANGO_PASS)
if not sys_db.has_database(ARANGO_DB_NAME):
    sys_db.create_database(ARANGO_DB_NAME)
    print(f"✅ '{ARANGO_DB_NAME}' veritabanı sıfırdan oluşturuldu.")

# Kendi veritabanımıza bağlanıyoruz
db = client.db(ARANGO_DB_NAME, username=ARANGO_USER, password=ARANGO_PASS)

# Document Koleksiyonları yoksa oluşturuyoruz
document_collections = ['News', 'Authors', 'Sources']
for coll in document_collections:
    if not db.has_collection(coll):
        db.create_collection(coll)
        print(f"✅ '{coll}' koleksiyonu oluşturuldu.")

news_collection = db.collection('News')
authors_collection = db.collection('Authors')
sources_collection = db.collection('Sources')

# RSS kaynak listesi 
rss_sources = [
    {"name": "BBC Türkçe", "url": "https://feeds.bbci.co.uk/turkce/rss.xml"},
    {"name": "NTV Haber", "url": "https://www.ntv.com.tr/son-dakika.rss"},
    {"name": "Habertürk", "url": "https://www.haberturk.com/rss/manset.xml"},
    {"name": "TRT Haber", "url": "https://www.trthaber.com/manset_articles.rss"},
    {"name": "Sözcü", "url": "https://www.sozcu.com.tr/rss/tum-haberler.xml"},
    {"name": "Hürriyet", "url": "https://www.hurriyet.com.tr/rss/anasayfa"},
    {"name": "Cumhuriyet", "url": "https://www.cumhuriyet.com.tr/rss"},
    {"name": "T24", "url": "https://t24.com.tr/rss"},
    {"name": "CNN Türk", "url": "https://www.cnnturk.com/feed/rss/all/news"},
]

toplam_eklenen = 0

print("Çoklu veri cekme islemi baslatılıyor...\n")

# Her bir kaynağı sırayla dönüyoruz
for source in rss_sources:
    source_name = source["name"]
    rss_url = source["url"]
    
    print(f"[{source_name}] kaynağına bağlanılıyor...")
    
    # Kaynak için bir hash oluştur eğer bu hash daha önce yoksa collectiona ekle
    source_key = generate_safe_key(source_name)
    if not sources_collection.has(source_key):
        sources_collection.insert({
            '_key': source_key,
            'name': source_name,
            'type': 'News Website'
        })

    # İlgili kaynağın RSS akışını çek
    feed = feedparser.parse(rss_url)
    kaynak_eklenen = 0
    
    for entry in feed.entries:
        title = entry.get('title', 'Başlıksız Haber')
        content = entry.get('summary', 'İçerik bulunamadı.')
        date = entry.get('published', 'Tarih yok')
        
        # Farklı RSS ler yazarı farklı formatta verebilir ,yoksa kaynağın adını yazar yapıyoruz
        author_name = entry.get('author', f"{source_name} Editörü") 

        #Yazar için adı kullanılarak benzersiz hash oluştur
        author_key = generate_safe_key(author_name) 

        #Haber için benzersiz olan haber linkini kulllarak benzersiz hash oluşturuyoruz
        news_key = generate_safe_key(entry.link) 



        # Yazar Ekleme
        if not authors_collection.has(author_key):
            authors_collection.insert({
                '_key': author_key,
                'name': author_name,
                'type': 'Journalist'
            })

        # Haber Ekleme
        if not news_collection.has(news_key):
            news_collection.insert({
                '_key': news_key,
                'title': title,
                'content': content,
                'date': date,
                'source': source_name,
                'author': author_name
            })
            kaynak_eklenen += 1
            toplam_eklenen += 1
            
    print(f"--> {source_name} kaynağından {kaynak_eklenen} yeni haber basarıyla kaydedildi.\n")

print("-" * 40)
print(f"Veritabanına toplam {toplam_eklenen} yeni haber aktarıldı.")