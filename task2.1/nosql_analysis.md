Section A: Limitations of RDBMS:- 

When data adheres to a fixed, well-defined structure, relational databases like MySQL or PostgreSQL function well. However, FlexiMart's product catalog is anticipated to expand with an extensive range of product kinds, which poses an assortment of challenges for an RDBMS.

First of all, various products need distinct qualities. In other words, while shoes require size, color, and material, laptops require necessities like RAM, processor, and storage. These variations would necessitate either numerous nullable columns or numerous subtype tables in a model that is relational, which would make the structure complicated and ineffective.

Second, managing frequent schema changes in RDBMS is challenging. Table structures must be changed when new product kinds or attributes are added. This can result in downtime, difficulties with data migration, and higher maintenance costs.

Finally, it is not natural for relational databases to store customer reviews with nested data (ratings, comments, timestamps, replies). It enhances query complexity and lowers performance by having numerous related tables and joins. RDBMS is less adaptable for quickly changing, heterogeneous product data because of these restrictions.

Section B: NoSQL Benefits:-
MongoDB's adaptable, document-based data model effectively conquers the limitations of relational databases. MongoDB allows each product document to store only the attributes pertinent to that product type because it does not require a set schema, in contrast to RDBMS. For instance, fields like RAM, processor, and storage may be included in a laptop document, whereas size, color, and material may be included in a shoe document, all inside the same collection. Frequent schema changes are no longer necessary thanks to this flexibility.

MongoDB is perfect for keeping customer reviews directly into product documents because it also allows embedded documents. Nesting reviews, ratings, timestamps, and even answers inside a product record can improve read performance for product detail pages and eliminate the need for complicated joins.

In addition, MongoDB is built for sharding for horizontal scalability. MongoDB can distribute data over several servers as FlexiMart's product catalog and user base expand, guaranteeing high availability, improved performance, and seamless scalability without required extensive architectural modifications.

Section C:Trade-offs of Using MongoDB-
Although MongoDB is more flexible and scalable than MySQL, there are some drawbacks. Weaker support for intricate transactions and joins is one significant trade-off. Relational database systems are more appropriate for circumstances that call for stringent ACID transactions and multi-table joins, which are typical in order processing and financial reporting.

Data validation and consistency are further limitations. Strict data standards are more difficult to uphold at the database level since MongoDB has a flexible structure. Product data may be stored erratically or incompletely if application-level validation is not done carefully. Therefore, MySQL is still more trustworthy for structured transactional data, even while MongoDB is perfect for flexible product catalogs.