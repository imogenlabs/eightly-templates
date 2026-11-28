<?php
// AgenDAV settings. Values come from the container's environment so the
// install form owns them; see https://github.com/agendav/agendav/blob/2.4.0/web/config/default.settings.php
$app['site.title'] = 'AgenDAV';
$app['log.path'] = '/var/www/agendav/web/var/log/';
$app['csrf.secret'] = getenv('AGENDAV_CSRF_SECRET');
$app['db.options'] = [
    'dbname' => 'agendav',
    'user' => 'agendav',
    'password' => getenv('AGENDAV_DB_PASSWORD'),
    'host' => 'agendav-db',
    'driver' => 'pdo_mysql',
];
$app['caldav.baseurl'] = getenv('AGENDAV_CALDAV_URL');
$app['caldav.baseurl.public'] = getenv('AGENDAV_CALDAV_URL');
$app['caldav.authmethod'] = 'basic';
$app['caldav.publicurls'] = true;
$app['defaults.timezone'] = getenv('TZ') ?: 'UTC';
