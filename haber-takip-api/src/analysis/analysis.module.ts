import { Module } from '@nestjs/common';
import { AnalysisResolver } from './analysis.resolver';
import { ArangoService } from '../database/arango.service';

@Module({
    providers: [AnalysisResolver, ArangoService],
})
export class AnalysisModule { }