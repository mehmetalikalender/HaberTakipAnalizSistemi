import { ObjectType, Field, Float, Int } from '@nestjs/graphql';


// Benzer haber analizi için döndürülecek sonuç şablonu
@ObjectType()
export class SimilarNewsResult {
    @Field()
    Ana_Haber: string;

    @Field()
    Benzer_Haber: string;

    @Field(() => Float)
    Benzerlik_Skoru: number;
}


// Yazar aktivitesi analizi için sonuç şablonu
@ObjectType()
export class AuthorActivity {
    @Field()
    Yazar: string;

    @Field()
    Aktif_Platform: string;

    @Field(() => Int)
    Yayinlanan_Haber_Sayisi: number;
}


// viral haber analizi için sonuç şablonu
@ObjectType()
export class ViralNewsResult {
    @Field()
    Orjinal_Haber: string;

    @Field()
    Kaynak_Icerigi: string;

    @Field(() => Int)
    Farkli_Medyada_Tekrar_Edilme_Sayisi: number;
}