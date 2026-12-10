-- MySQL 8.0 structure. Select the target database before running.
-- Existing tables and rows are preserved; use a new database for a clean test.

CREATE TABLE IF NOT EXISTS `dim_asset` (
  `asset_key` int unsigned NOT NULL AUTO_INCREMENT,
  `asset_id` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ticker` varchar(32) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `asset_class` varchar(80) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `sub_asset_class` varchar(120) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `currency_listed` char(3) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `creation_date` date DEFAULT NULL,
  `vehicle_type` varchar(60) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `replication_method` varchar(40) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `distribution_policy` varchar(40) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `bolsa_domicile` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `country_domicile` varchar(80) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `region_domicile` varchar(80) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `continent_domicile` varchar(40) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `development_domicile` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `spain_exposure` decimal(7,4) DEFAULT NULL,
  `china_exposure` decimal(7,4) DEFAULT NULL,
  `us_exposure` decimal(7,4) DEFAULT NULL,
  `japan_exposure` decimal(7,4) DEFAULT NULL,
  `canada_exposure` decimal(7,4) DEFAULT NULL,
  `america_exposure` decimal(7,4) DEFAULT NULL,
  `asia_exposure` decimal(7,4) DEFAULT NULL,
  `europe_exposure` decimal(7,4) DEFAULT NULL,
  `developed_exposure` decimal(7,4) DEFAULT NULL,
  `emerging_exposure` decimal(7,4) DEFAULT NULL,
  `is_global` tinyint(1) DEFAULT NULL,
  `is_commodity` tinyint(1) DEFAULT NULL,
  PRIMARY KEY (`asset_key`),
  UNIQUE KEY `uq_asset_id` (`asset_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `dim_date` (
  `date_key` int unsigned NOT NULL,
  `day` date NOT NULL,
  `week_day` varchar(10) COLLATE utf8mb4_unicode_ci NOT NULL,
  `month` tinyint unsigned NOT NULL,
  `quarter` tinyint unsigned NOT NULL,
  `year` smallint unsigned NOT NULL,
  PRIMARY KEY (`date_key`),
  UNIQUE KEY `uq_day` (`day`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `dim_geography_of_analysis` (
  `geography_key` int unsigned NOT NULL AUTO_INCREMENT,
  `geo_code` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `country` varchar(80) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `region` varchar(80) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `continent` varchar(40) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `development` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  PRIMARY KEY (`geography_key`),
  UNIQUE KEY `uq_geo_code` (`geo_code`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `fact_asset_performace` (
  `date_key` int unsigned NOT NULL,
  `asset_key` int unsigned NOT NULL,
  `geography_key` int unsigned NOT NULL,
  `close_price` decimal(24,10) DEFAULT NULL,
  `trading_volume` decimal(30,8) DEFAULT NULL,
  PRIMARY KEY (`date_key`,`asset_key`,`geography_key`),
  KEY `idx_2_asset_key` (`asset_key`),
  KEY `idx_3_geography_key` (`geography_key`),
  CONSTRAINT `fk_1` FOREIGN KEY (`date_key`) REFERENCES `dim_date` (`date_key`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `fk_2` FOREIGN KEY (`asset_key`) REFERENCES `dim_asset` (`asset_key`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `fk_3` FOREIGN KEY (`geography_key`) REFERENCES `dim_geography_of_analysis` (`geography_key`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `fact_macro_observations` (
  `date_key` int unsigned NOT NULL,
  `geography_key` int unsigned NOT NULL,
  `VIX_level` decimal(24,8) DEFAULT NULL,
  `CPI_level` decimal(24,8) DEFAULT NULL,
  `policy_rate` decimal(24,8) DEFAULT NULL,
  `unemployment_level` decimal(24,8) DEFAULT NULL,
  `GDP` decimal(24,8) DEFAULT NULL,
  PRIMARY KEY (`date_key`,`geography_key`),
  KEY `idx_5_geography_key` (`geography_key`),
  CONSTRAINT `fk_4` FOREIGN KEY (`date_key`) REFERENCES `dim_date` (`date_key`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `fk_5` FOREIGN KEY (`geography_key`) REFERENCES `dim_geography_of_analysis` (`geography_key`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
