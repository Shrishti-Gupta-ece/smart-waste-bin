# Integrations (all optional)

## 1. Dashboard map + collection route (built in)
- Install `node-red-contrib-web-worldmap` in Node-RED (Manage palette). Map: http://localhost:1880/worldmap (also embedded in the dashboard).
- Markers: green < 50 %, orange 50-80 %, red >= 80 %.
- "Bin Status & Route" table builds a Google Maps link: nearest-neighbour order over bins >= 80 %, starting from the depot. Change `DEPOT` in the *build table + route* function node. Google Maps URLs allow up to 9 waypoints.

## 2. Acknowledge + reminders (built in)
- Click **Acknowledge** on a FULL bin row, or the *Acknowledge all* button. Unacknowledged full bins trigger a reminder every 10 min (inject node, change as needed). Ack resets automatically when the bin drops below 70 %.

## 3. Telegram alerts to staff phone (free, recommended "staff mobile app")
1. Telegram -> @BotFather -> `/newbot` -> copy the token.
2. Send any message to your bot, then open `https://api.telegram.org/bot<TOKEN>/getUpdates` and copy `chat.id`.
3. Node-RED: open function **telegram** and set `TOKEN` and `CHAT`. Deploy.

## 4. SMS / generic webhook
Open function **webhook** and set `URL`. Works with IFTTT Webhooks (`value1..3`), Zapier/Make catch-hooks, or your own Twilio gateway. For direct Twilio SMS, change the URL to the Twilio Messages API and add basic auth in the *http request* node.

## 5. Email
Open the **e-mail** node: set your SMTP server, username and app password (Gmail: enable 2-step verification, create an App Password). The node's *Name* field is the recipient address.

## 6. ThingSpeak (Step 6)
1. Create a channel with fields: Level %, Temp, Humidity, Distance.
2. Either flash firmware with `USE_THINGSPEAK 1` + write key, or run the bridge:
   `python analytics/thingspeak_bridge.py --bin bin01 --key WRITE_KEY --host broker.hivemq.com`
3. Time-to-full: paste `analytics/thingspeak_time_to_full.m` into a MATLAB Analysis app.
Free tier = one update per ~15 s per channel, so one channel per bin.

## 7. Blynk (Step 5, option B)
Create a template with datastreams V1 level (double 0-100), V2 temp, V3 hum, V4 alert (int 0/1). Add Gauge (V1), Chart (V2), LED (V4). Copy the device auth token into `BLYNK_TOKEN`, set `USE_BLYNK 1`, flash.

## 8. AWS IoT Core (advanced, Step 6)
1. IoT Core -> create Thing + certificate; attach a policy allowing connect/publish.
2. Create DynamoDB table (`bin_id` S, `ts` N) and an SNS topic (subscribe your email/SMS).
3. Create the Lambda from `aws/lambda_alert.py` (env `TABLE`, `TOPIC_ARN`; give it DynamoDB PutItem + SNS Publish).
4. IoT rule: `SELECT *, timestamp() AS ts FROM 'smartbin_demo_x7k2/+/data'` -> Lambda action.
This part could not be executed here; test it with the AWS console's MQTT test client first.
