import { Injectable, OnModuleInit, OnModuleDestroy } from '@nestjs/common';
import { Database } from 'arangojs';

@Injectable()
export class ArangoService implements OnModuleInit, OnModuleDestroy {
    public db: Database;

    constructor() {
        // process.env ile Dockerdan gelen ayarları okuyoruz.
        // sonrasındaki varsayılan değerleri kullanır.
        this.db = new Database({
            url: process.env.ARANGO_URL || 'http://127.0.0.1:8529',
            databaseName: process.env.ARANGO_DB_NAME || 'HaberTakipDB',
            auth: {
                username: process.env.ARANGO_USER || 'root',
                password: process.env.ARANGO_PASS || 'password_ArangoDB'
            },
        });
    }

    // Modül ayağa kalktığında çalışacak fonksiyon
    async onModuleInit() {
        try {
            const version = await this.db.version();
            console.log(`✅ ArangoDB Başarıyla Bağlandı! Versiyon: ${version.version}`);
        } catch (error) {
            console.error('❌ ArangoDB Bağlantı Hatası:', error.message);
        }
    }

    // Sunucu kapatıldığında bağlantıyı temizleyecek fonksiyon
    onModuleDestroy() {
        this.db.close();
        console.log('🛑 ArangoDB Bağlantısı Kapatıldı.');
    }
}