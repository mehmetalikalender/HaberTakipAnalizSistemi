import { Resolver, Query } from '@nestjs/graphql';
import { News } from './news.model';
import { ArangoService } from '../database/arango.service';


@Resolver(() => News) // Apollı servisinde bu sınıfın bir GraphQL resolver olduğunu belirtiyoruz
export class NewsResolver {
    // ArangoDB servisimizi bu sınıfa enjekte ediyoruz
    constructor(private readonly arangoService: ArangoService) { }

    // ilk 10 haber kaydını döndüren bir GraphQL sorgusu
    // Front-end'in çağıracağı ilk uç noktamız: getAllNews
    // Quert : veri okuma işlemi yapılacak =>[News] bir haber dizisi dönecegiz.
    @Query(() => [News], { name: 'getAllNews' })
    async getNewsList(): Promise<News[]> {
        try {
            const cursor = await this.arangoService.db.query(
                `FOR n IN News LIMIT 10 RETURN n`
            );
            return await cursor.all();
        } catch (error) {
            throw new Error(`Haberler çekilirken hata oluştu: ${error.message}`);
        }
    }
}