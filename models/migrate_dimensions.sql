-- Non-destructive migration for an existing financial_dw database.
-- Select financial_dw first, then run the generated load_dimensions.sql.
-- Surrogate geography_key remains INT; geo_code remains the public RDF identifier.
ALTER TABLE dim_geography_of_analysis
  MODIFY geo_code VARCHAR(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  MODIFY country VARCHAR(80) COLLATE utf8mb4_unicode_ci DEFAULT NULL;

-- Remove only the three unwanted columns, if an earlier migration added them.
SET @dimension_drop_columns = (
  SELECT GROUP_CONCAT(CONCAT('DROP COLUMN `', COLUMN_NAME, '`') SEPARATOR ', ')
  FROM information_schema.COLUMNS
  WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'dim_geography_of_analysis'
    AND COLUMN_NAME IN ('wikidata_id', 'latitude', 'longitude')
);
SET @dimension_migration = IF(
  @dimension_drop_columns IS NULL,
  'SELECT ''No unwanted geography columns present'' AS migration_status',
  CONCAT('ALTER TABLE dim_geography_of_analysis ', @dimension_drop_columns)
);
PREPARE dimension_migration_stmt FROM @dimension_migration;
EXECUTE dimension_migration_stmt;
DEALLOCATE PREPARE dimension_migration_stmt;
