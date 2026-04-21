import { Resolver, Query, Args } from '@nestjs/graphql';
import { SimilarNewsResult, AuthorActivity, ViralNewsResult } from './analysis.model';
import { ArangoService } from '../database/arango.service';

@Resolver()
export class AnalysisResolver {
    constructor(private readonly arangoService: ArangoService) { }

    // Benzer haber analizi için api uç noktası
    // getSimilarNews
    @Query(() => [SimilarNewsResult], { name: 'getSimilarNews' })
    async getSimilarNews(
        // Belirli bir haberin ID sine göre benzer haberleri getirecek
        @Args('newsId') newsId: string,
    ): Promise<SimilarNewsResult[]> {// SimilarNewsResult veri tipinde bir dizi döndür
        try {
            // Arango db sorgusu
            const aqlQuery = `
        FOR merkez_haber IN News
            FILTER merkez_haber._id == @hedef_id 
            
            FOR benzer_haber, bag_oku IN 1..1 ANY merkez_haber RELATED_TO
                SORT bag_oku.similarity_score DESC
                
                RETURN {
                    "Ana_Haber": merkez_haber.title,
                    "Benzer_Haber": benzer_haber.title,
                    "Benzerlik_Skoru": bag_oku.similarity_score
                }
      `;
            const cursor = await this.arangoService.db.query(aqlQuery, {
                hedef_id: newsId,
            });

            return await cursor.all();
        } catch (error) {
            throw new Error(`Analiz çalistirilirken hata olustu: ${error.message}`);
        }
    }

    //Yazar aktivitesi analizi için api uç noktası
    // getAuthorActivity
    @Query(() => [AuthorActivity], { name: 'getAuthorActivity' })
    async getAuthorActivity(
        @Args('authorName') authorName: string, // Yazar adın parametre olarak al
    ): Promise<AuthorActivity[]> { // AuthorActivity veri tipinde bir dizi döndür
        try {
            const aqlQuery = `
        FOR yazar IN Authors
            FILTER yazar.name == @yazar_adi
            
            FOR haber IN INBOUND yazar WRITTEN_BY
                FOR kaynak IN OUTBOUND haber PUBLISHED_IN
                    COLLECT platform = kaynak.name WITH COUNT INTO haber_sayisi
                    
                    SORT haber_sayisi DESC
                    
                    RETURN {
                        "Yazar": @yazar_adi,
                        "Aktif_Platform": platform,
                        "Yayinlanan_Haber_Sayisi": haber_sayisi
                    }
      `;
            const cursor = await this.arangoService.db.query(aqlQuery, {
                yazar_adi: authorName,
            });

            return await cursor.all();
        } catch (error) {
            throw new Error(`Yazar analizi çalıştırılırken hata oluştu: ${error.message}`);
        }
    }


    // Viral haber analizi için api uç noktası
    // Belirli bir kaynaktan çıkan haberlerin gazatelerde tekrar edilme oranı
    // getViralNews
    @Query(() => [ViralNewsResult], { name: 'getViralNews' })
    async getViralNews(
        @Args('sourceName') sourceName: string,
    ): Promise<ViralNewsResult[]> {
        try {
            const aqlQuery = `
        FOR kaynak IN Sources
            FILTER kaynak.name == @kaynak_adi
            
            // kaynaktan çıkan orjinal haberler
            FOR orijinal_haber IN INBOUND kaynak PUBLISHED_IN
                
                //  orijinal habere benzeyen diğer haberler
                FOR benzer_haber IN 1..1 ANY orijinal_haber RELATED_TO
                    
                    //  Benzer haberlerin yayınlandığı diğer kaynaklar
                    FOR benzer_kaynak IN OUTBOUND benzer_haber PUBLISHED_IN
                        
                        // Twitter dışındaki tekrarları say
                        FILTER benzer_kaynak.name != @kaynak_adi
                    
                        COLLECT 
                            orjinal_baslik = orijinal_haber.title, 
                            orjinal_icerik = orijinal_haber.content 
                        WITH COUNT INTO yayilim_sayisi
                        
                        SORT yayilim_sayisi DESC
                        LIMIT 10
                        
                        RETURN {
                            "Orjinal_Haber": orjinal_baslik,
                            "Kaynak_Icerigi": orjinal_icerik,
                            "Farkli_Medyada_Tekrar_Edilme_Sayisi": yayilim_sayisi
                        }
      `;
            const cursor = await this.arangoService.db.query(aqlQuery, {
                kaynak_adi: sourceName,
            });

            return await cursor.all();
        } catch (error) {
            throw new Error(`Yayılım analizi çalıştırılırken hata oluştu: ${error.message}`);
        }
    }

}