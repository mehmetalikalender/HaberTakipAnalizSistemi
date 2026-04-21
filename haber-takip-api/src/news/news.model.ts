import { ObjectType, Field, ID } from '@nestjs/graphql';


// Haber nesnesi için GraphQL Object Type tanımı
// Veri tababında bu veriler talep edilebilir.
@ObjectType()
export class News {
    @Field(() => ID)
    _id: string;

    @Field()
    title: string;

    @Field()
    content: string;

    @Field({ nullable: true })
    author?: string;

    @Field({ nullable: true })
    source?: string;
}