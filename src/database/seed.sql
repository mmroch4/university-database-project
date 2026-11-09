INSERT INTO users (username) VALUES
    ('ana'),
    ('bruno'),
    ('carla');

INSERT INTO posts (author_id, title) VALUES
    ((SELECT id FROM users WHERE username = 'ana'),   'Primeiro post'),
    ((SELECT id FROM users WHERE username = 'ana'),   'Segundo post'),
    ((SELECT id FROM users WHERE username = 'bruno'), 'Olá a todos');
