% ThingSpeak MATLAB Analysis: time-to-full for Field 1 (Level %)
readChannelID = YOUR_CHANNEL_ID;
readAPIKey = 'YOUR_READ_API_KEY';
[lvl, t] = thingSpeakRead(readChannelID, 'Fields', 1, 'NumMinutes', 60, 'ReadKey', readAPIKey);
hrs = hours(t - t(1));
p = polyfit(hrs, lvl, 1);            % slope = % per hour
if p(1) > 0.01
    disp(['Time to full: ', num2str((100 - lvl(end)) / p(1)), ' hours']);
else
    disp('Not filling');
end
