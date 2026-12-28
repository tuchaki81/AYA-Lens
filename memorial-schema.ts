import {sqliteTable,text,integer} from 'drizzle-orm/sqlite-core'
export const entries=sqliteTable('entries',{
 id:integer('id').primaryKey({autoIncrement:true}),
 created:integer('created').notNull(),
 kind:text('kind').notNull(),
 title:text('title').notNull(),
 body:text('body').notNull(),
 author:text('author').notNull(),
 reply:integer('reply'),
 fingerprint:text('fingerprint').notNull().unique(),
})
