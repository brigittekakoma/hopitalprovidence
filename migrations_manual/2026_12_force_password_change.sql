-- Hôpital La Providence: forcer le remplacement des mots de passe temporaires.
ALTER TABLE users
ADD COLUMN IF NOT EXISTS must_change_password BOOLEAN NOT NULL DEFAULT FALSE;
