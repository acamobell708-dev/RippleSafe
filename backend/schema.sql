CREATE TABLE UserTargets (
    id INT PRIMARY KEY AUTO_INCREMENT,
    email_address VARCHAR(255) NOT NULL UNIQUE,
    first_name VARCHAR(255) NOT NULL,
    last_name VARCHAR(255) NOT NULL
);

CREATE TABLE PhishingTypes (
    id INT PRIMARY KEY AUTO_INCREMENT,
    Name VARCHAR(255) NOT NULL -- "Bank", "Romance", "Package", etc.
);

CREATE TABLE EmailTemplates (
    id INT PRIMARY KEY AUTO_INCREMENT,
    phishing_type_id INT NOT NULL,
    subject_template TEXT NOT NULL, 
    body_template TEXT NOT NULL,
    FOREIGN KEY (phishing_type_id) REFERENCES PhishingTypes(id) ON DELETE CASCADE
);

CREATE TABLE Attack (
    attack INT PRIMARY KEY AUTO_INCREMENT,
    email_template_id INT NOT NULL,
    user_target_id INT NOT NULL,
    link_redirect_url VARCHAR(255) NOT NULL,
    sent BOOL NOT NULL,
    successful BOOL NOT NULL,
    FOREIGN KEY (email_template_id) REFERENCES EmailTemplates(id) ON DELETE CASCADE,
    FOREIGN KEY (user_target_id) REFERENCES UserTargets(id) ON DELETE CASCADE
);

CREATE TABLE PictureAssets (
    id INT PRIMARY KEY AUTO_INCREMENT,
    blob_storage_url VARCHAR(255) NOT NULL
);

CREATE TABLE EmailTemplatePictureAssets (
    email_template_id INT,
    picture_asset_id INT,
    PRIMARY KEY (email_template_id, asset_id),
    FOREIGN KEY (email_template_id) REFERENCES EmailTemplates(id) ON DELETE CASCADE,
    FOREIGN KEY (picture_asset_id) REFERENCES PictureAssets(id) ON DELETE CASCADE
);

