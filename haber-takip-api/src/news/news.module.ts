import { Module } from '@nestjs/common';
import { NewsResolver } from './news.resolver';
import { ArangoService } from '../database/arango.service';

@Module({
    providers: [NewsResolver, ArangoService],
})
export class NewsModule { }