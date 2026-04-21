import random
import hashlib
from datetime import datetime, timedelta
from arango import ArangoClient
import os
def generate_safe_key(text):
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

# Kaynağı Ekleme
source_name = "Twitter"
source_key = generate_safe_key(source_name)
if not sources_collection.has(source_key):
    sources_collection.insert({'_key': source_key, 'name': source_name, 'type': 'Social Media'})

# ArangoDb den mevcut rss haberlerini cekme 
cursor = db.aql.execute("FOR n IN News FILTER n.source != 'Twitter' RETURN n.title")
rss_haber_basliklari = [doc for doc in cursor]

if not rss_haber_basliklari:
    rss_haber_basliklari = ["Örnek Haber Başlığı 1", "Örnek Haber Başlığı 2"]

# Sahte veriler
yazarlar = ["Mehmet Ali Kalender", "Ayten Yılmaz", "Canan Demir", "Mehmet Öztürk", "Nilüfer Kaya", "Ali Veli", "Zeynep Çelik"]
anahtar_kelimeler = ["ekonomi", "enflasyon", "teknoloji", "yapay zeka", "spor", "siyaset", "seçim", "borsa"]
yorumlar = [
    "Bu konu hakkında ne düşünüyorsunuz?",
    "Kesinlikle katılıyorum.",
    "Büyük bir gelişme, piyasaları etkileyecektir.",
    "Beklenen oldu.",
    "Durum hiç iç açıcı değil."
]

print("twitter verileri üretiliyor ve ArangoDB ye aktarılıyor...\n")
eklenen_tweet = 0
uretilecek_tweet_sayisi = 500

for i in range(uretilecek_tweet_sayisi):
    yazar = random.choice(yazarlar)
    
    # %50 ihtimalle gazete haberini paylaşıyor 
    if random.random() > 0.5:
        haber_basligi = random.choice(rss_haber_basliklari)
        konu = random.choice(anahtar_kelimeler)
        tweet_icerik = f"{haber_basligi} - {random.choice(yorumlar)} #{konu}"
    else:
        konu = random.choice(anahtar_kelimeler)
        tweet_icerik = f"{konu.capitalize()} piyasalarında bugün hareketli saatler yaşanıyor. Detaylar yakında. #{konu}"

    # Tarihleri son 30 güne rastgele dağıtma
    rastgele_gun = random.randint(0, 30)
    tarih = (datetime.now() - timedelta(days=rastgele_gun)).strftime("%Y-%m-%d")

    # Veritabanına yazma işlemleri
    author_key = generate_safe_key(yazar)
    if not authors_collection.has(author_key):
        authors_collection.insert({'_key': author_key, 'name': yazar, 'type': 'Social Media User'})
        
    news_key = generate_safe_key(tweet_icerik + str(i)) # Aynı tweet içeriği birden fazla kez atılabilir diye i eklendi uniqe bir key oluiması için
    if not news_collection.has(news_key):
        news_collection.insert({
            '_key': news_key,
            'title': f"Tweet by {yazar}",
            'content': tweet_icerik,
            'date': tarih,
            'source': "Twitter",
            'author': yazar
        })
        eklenen_tweet += 1

print("-" * 40)
print(f"İşlem Tamamlandı. Toplam {eklenen_tweet} adet yapılandırılmış Twitter verisi ArangoDB'ye kaydedildi.")