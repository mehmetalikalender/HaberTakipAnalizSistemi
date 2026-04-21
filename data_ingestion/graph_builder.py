from arango import ArangoClient
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import hashlib
import os

# Çevresel değişkenleri (veya varsayılan değerleri) alıyoruz
ARANGO_URL = os.getenv("ARANGO_URL", "http://localhost:8529")
ARANGO_USER = os.getenv("ARANGO_USER", "root")
ARANGO_PASS = os.getenv("ARANGO_PASS", "password_ArangoDB")
ARANGO_DB_NAME = os.getenv("ARANGO_DB_NAME", "HaberTakipDB")

client = ArangoClient(hosts=ARANGO_URL)
#  veritabanımıza bağlanıyoruz
db = client.db(ARANGO_DB_NAME, username=ARANGO_USER, password=ARANGO_PASS)

# Edge ilişki Koleksiyonları yoksa oluşturuyoruz 
edge_collections = ['WRITTEN_BY', 'PUBLISHED_IN', 'RELATED_TO']
for edge_coll in edge_collections:
    if not db.has_collection(edge_coll):
        db.create_collection(edge_coll, edge=True) # edge=True ArangoDB'ye bunun bir ok olduğunu söyler
        print(f"✅ '{edge_coll}' (Edge) koleksiyonu oluşturuldu.")

# Koleksiyonları koda bağlıyoruz
news_collection = db.collection('News')
authors_collection = db.collection('Authors')
sources_collection = db.collection('Sources')
written_by = db.collection('WRITTEN_BY')
published_in = db.collection('PUBLISHED_IN')
related_to = db.collection('RELATED_TO')
print("Faz 3 Başlatılıyor: Graf Bağlantıları Kuruluyor...\n")

# Bagların kurulması WRITTEN_BY - PUBLISHED_IN
print("Yazar ve Kaynak iliskiler WRITTEN_BY, PUBLISHED_IN olusturuluyor...")
cursor = db.aql.execute("FOR n IN News RETURN n") # Tum haberler veritabanından çekilir
news_list = [doc for doc in cursor] # Haberleri listeye dönüştür

for news in news_list:
    news_id = news['_id'] # News/_key
    author_name = news.get('author') # Yazar adı 
    source_name = news.get('source')# Kaynak adı

    # WRITTEN_BY Bağı
    if author_name:
        author_key = hashlib.md5(author_name.encode('utf-8')).hexdigest() # Yazar adını hasle ve yazarın veri tabanındaki key değerini oluştur
        author_id = f"Authors/{author_key}" # Yazarın id değeri = collection/key
        if authors_collection.has(author_key): # Eğer bu id ile yazar varsa
            edge_key = hashlib.md5(f"{news_id}_{author_id}".encode('utf-8')).hexdigest() # Bu ilişiyi e aity benzersiz bir key newsid+authorid ile oluştur.
            if not written_by.has(edge_key): # Eğer daha önce böyle bir id yoksa/ aynı oktan(ilişkiden) birden fazla olmasını engeller
                written_by.insert({'_key': edge_key, '_from': news_id, '_to': author_id}) # news den yazara bir ilişki oluştur written by dokumanına kaydet

    # PUBLISHED_IN Bağı
    if source_name:
        source_key = hashlib.md5(source_name.encode('utf-8')).hexdigest() #Kaynak adını hasle ve kaynağın db deki key değerini oluştur.
        source_id = f"Sources/{source_key}" #Kaynak id si 
        if sources_collection.has(source_key): # Eğer bu kaynak gerçekten varsa
            edge_key = hashlib.md5(f"{news_id}_{source_id}".encode('utf-8')).hexdigest() # İlişkiye ait benzersiz key oluştur.
            if not published_in.has(edge_key): # bu ilişki daha önce yoksa, birden fazla kayıt olmasını engelleri
                published_in.insert({'_key': edge_key, '_from': news_id, '_to': source_id}) # published in e bu ilişkiyi kaydet, news den source a 

# NLP ile Akıllı Ağ örme RELATED_TO
print("\n Doğal Dil İşleme ile anlamsal haber benzerlikleri hesaplanıyor...")

news_ids = [n['_id'] for n in news_list]
# Daha yüksek analiz tutarlılığı için haber başlığı ve içeriği birleştirilerek işleme alınmaktadır.
news_texts = [f"{n.get('title', '')} {n.get('content', '')}" for n in news_list]

if len(news_texts) > 1:
    # metinlerin matematiksel vektörlere(TF-IDF) donusturulmesi
    vectorizer = TfidfVectorizer()
    tfidf_matrix = vectorizer.fit_transform(news_texts) # Var olan kelimelerin agğırlıkları

    # N x N boyutunda cosinus benzerliği matrisinin oluşturulması 
    similarity_matrix = cosine_similarity(tfidf_matrix) # Haberlerin birbirleriyle benzerlik oranı matrisi NxN


    benzerlik_esigi = 0.30 # %30 ve üzeri benzerlik gösteren haberler ilişkilendirilecektir.
    kurulan_bag_sayisi = 0

    # Karesel matrisin taranarak (tekrar eden bağları engellemek için sadece üst üçgen) ilişkilerin tespit edilmesi
    for i in range(len(news_ids)):
        for j in range(i + 1, len(news_ids)): 
            similarity_score = similarity_matrix[i][j]
            
            if similarity_score >= benzerlik_esigi:
                from_id = news_ids[i]
                to_id = news_ids[j]
                
                edge_key = hashlib.md5(f"{from_id}_{to_id}".encode('utf-8')).hexdigest() # newsid+newsid ile benzersiz id oluşturulur 
                if not related_to.has(edge_key):
                    related_to.insert({ # newt to news ilişkisi oluşturulur
                        '_key': edge_key, 
                        '_from': from_id, 
                        '_to': to_id,
                        'similarity_score': round(similarity_score, 2) # Benzerlik oranı analizlerde kullanılmak üzere kaydedilir
                    })
                    kurulan_bag_sayisi += 1

    print(f"Başarılı! Makine öğrenmesi ile {kurulan_bag_sayisi} adet 'RELATED_TO' ilişkisi tespit edildi ve eklendi.")
else:
    print("NLP analizi gerçekleştirebilmek için yeterli veri hacmi bulunamamıştır.")

print("-" * 40)
print("Sistemin veri mimarisi başarılı bir şekilde graf ağına dönüştürülmüştür.")