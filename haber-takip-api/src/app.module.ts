import { Module } from '@nestjs/common';
import { GraphQLModule } from '@nestjs/graphql';
import { ApolloDriver, ApolloDriverConfig } from '@nestjs/apollo';
import { join } from 'path';
import { ArangoService } from './database/arango.service';
import { NewsModule } from './news/news.module';
import { AnalysisModule } from "./analysis/analysis.module";
@Module({
  imports: [
    // GraphQL i projemize dahil ediyoruz
    GraphQLModule.forRoot<ApolloDriverConfig>({
      driver: ApolloDriver,
      // şema dosyasının otomatik oluşturulacağı yeri belirtiyoruz
      autoSchemaFile: join(process.cwd(), 'src/schema.gql'),
      // Tarayıcı üzerinden GraphQL test ekranını açmak için
      playground: true,
    }),
    NewsModule, // News modülünü app modulune ekle
    AnalysisModule, // Analysis modülünü app modulune ekle
  ],
  providers: [ArangoService],
})
export class AppModule { }