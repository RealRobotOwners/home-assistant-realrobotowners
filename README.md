# RealRobotOwners for Home Assistant

[![Open your Home Assistant instance and add this repository.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=RealRobotOwners&repository=home-assistant-realrobotowners&category=integration)
[![Validate](https://github.com/RealRobotOwners/home-assistant-realrobotowners/actions/workflows/validate.yaml/badge.svg)](https://github.com/RealRobotOwners/home-assistant-realrobotowners/actions/workflows/validate.yaml)

Asks you once whether you'd like to review your home robot for other owners. That's all it does.

[RealRobotOwners](https://realrobotowners.com/) collects reviews from people who have lived with a robot for months or years: what held up, what broke, and whether they'd buy it again.

## What it does

1. It finds the robots already in Home Assistant: robot vacuums, robot mowers, and self-cleaning litter boxes. You don't pick anything.
2. When you've had a robot for 6 months, it shows one notification: "How is your Roborock S7 holding up?", with a link to the review form.
3. The link opens the form with the maker, the model (when Home Assistant reports a model we list) and how long you've owned it already filled in. You can change any of it.
4. It never asks about the same robot again, whether you review it or not.

If Home Assistant doesn't know when a robot was added, it asks a week after you install this, and leaves "how long owned" for you to answer.

## What it doesn't do

- It sends nothing, anywhere. It makes no network calls. The only thing that reaches RealRobotOwners is a review you choose to write on the website.
- No sensors, entities, dashboards or stats.
- It's never triggered by errors, cleaning counts or anything the robot does. It asks on time owned only, so reviews aren't skewed toward good or bad moments.

## Install

1. Click the badge above, or in Home Assistant open **Settings → Marketplace**, choose **Add from link**, and paste
   `https://github.com/RealRobotOwners/home-assistant-realrobotowners` (type: Integration).
2. Install **RealRobotOwners**.
3. Open **Settings → Devices & services → Add integration**, search for **RealRobotOwners** and press **Submit**. There's nothing to fill in.

## Options

Open the integration and press **Configure**:

- **Ask after this many months of owning a robot** (default 6).
- **Never ask about these robots**: tick any robot you want left out.

## No-code alternative

Prefer an automation you can read line by line? The
[tenure check-in blueprint](https://realrobotowners.com/integrations/home-assistant/robot-tenure-checkin.yaml)
does the same job for one robot that you set up by hand.

## License

MIT
