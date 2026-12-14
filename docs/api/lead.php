<?php
/**
 * Trade Films — lead endpoint.
 * Receives JSON from the site's forms (consultation, quiz, cart order, patterns,
 * school booking, one-click order) and forwards it to Telegram and/or e-mail.
 *
 * Configure via environment variables or edit the constants below:
 *   TF_TG_TOKEN   – Telegram bot token (from @BotFather)
 *   TF_TG_CHAT    – chat id / group id that receives leads
 *   TF_MAIL_TO    – e-mail for copies (optional)
 */
header('Content-Type: application/json; charset=utf-8');
header('X-Content-Type-Options: nosniff');

$TG_TOKEN = getenv('TF_TG_TOKEN') ?: '';
$TG_CHAT  = getenv('TF_TG_CHAT')  ?: '';
$MAIL_TO  = getenv('TF_MAIL_TO')  ?: '';

if ($_SERVER['REQUEST_METHOD'] !== 'POST') { http_response_code(405); echo json_encode(['ok' => false, 'error' => 'method']); exit; }

$raw = file_get_contents('php://input', false, null, 0, 64000);
$d = json_decode($raw, true);
if (!is_array($d)) { http_response_code(400); echo json_encode(['ok' => false, 'error' => 'json']); exit; }

function s($v, $max = 500) { return mb_substr(trim(strip_tags((string)$v)), 0, $max); }
$phone = s($d['phone'] ?? '', 40);
if (strlen(preg_replace('/\D/', '', $phone)) < 10) { http_response_code(422); echo json_encode(['ok' => false, 'error' => 'phone']); exit; }

// naive rate limit: 5 leads / 10 min per IP
$ip = $_SERVER['REMOTE_ADDR'] ?? '0';
$rl = sys_get_temp_dir() . '/tf_lead_' . md5($ip);
$hits = array_filter(json_decode(@file_get_contents($rl) ?: '[]', true) ?: [], fn($t) => $t > time() - 600);
if (count($hits) >= 5) { http_response_code(429); echo json_encode(['ok' => false, 'error' => 'rate']); exit; }
$hits[] = time(); @file_put_contents($rl, json_encode(array_values($hits)));

$lines = ['🟠 ' . s($d['type'] ?? 'Заявка', 80), 'Ім’я: ' . s($d['name'] ?? '—', 80), 'Телефон: ' . $phone];
if (!empty($d['email'])) $lines[] = 'Email: ' . s($d['email'], 120);
foreach (($d['extra'] ?? []) as $k => $v) $lines[] = s($k, 60) . ': ' . s($v, 300);
if (!empty($d['items']) && is_array($d['items'])) {
  $lines[] = 'Товари:';
  foreach (array_slice($d['items'], 0, 50) as $i) $lines[] = '— ' . s($i['name'] ?? '', 200) . ' × ' . s($i['qty'] ?? '', 10) . ' ' . s($i['unitLabel'] ?? '', 10) . (!empty($i['sum']) ? ' = ' . s($i['sum'], 30) : '');
  if (!empty($d['total'])) $lines[] = 'Разом: ' . s($d['total'], 40);
}
if (!empty($d['message'])) $lines[] = 'Коментар: ' . s($d['message'], 1500);
if (!empty($d['utm']) && is_array($d['utm'])) $lines[] = 'UTM: ' . s(http_build_query($d['utm']), 300);
$lines[] = 'Сторінка: ' . s($d['page'] ?? '', 300);
$text = implode("\n", $lines);

$sent = false;
if ($TG_TOKEN && $TG_CHAT) {
  $ch = curl_init("https://api.telegram.org/bot{$TG_TOKEN}/sendMessage");
  curl_setopt_array($ch, [CURLOPT_POST => true, CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 8,
    CURLOPT_POSTFIELDS => ['chat_id' => $TG_CHAT, 'text' => $text, 'disable_web_page_preview' => 'true']]);
  $res = curl_exec($ch); $code = curl_getinfo($ch, CURLINFO_HTTP_CODE); curl_close($ch);
  $sent = $code === 200;
}
if ($MAIL_TO) {
  $ok = @mail($MAIL_TO, '=?UTF-8?B?' . base64_encode('Заявка з сайту: ' . s($d['type'] ?? '', 60)) . '?=', $text, "Content-Type: text/plain; charset=utf-8\r\n");
  $sent = $sent || $ok;
}
if (!$sent) { http_response_code(503); echo json_encode(['ok' => false, 'error' => 'not_configured']); exit; }
echo json_encode(['ok' => true]);
