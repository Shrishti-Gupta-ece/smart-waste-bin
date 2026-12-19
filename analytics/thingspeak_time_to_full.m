% MATLAB Analysis app / MATLAB Visualization on ThingSpeak: estimate time-to-full
channelID = 0;                 % <-- your channel ID
readKey   = 'YOUR_READ_KEY';   % leave '' for public channels
[level, t] = thingSpeakRead(channelID, 'Fields', 1, 'NumPoints', 100, 'ReadKey', readKey);
hrs   = hours(t - t(1));
p     = polyfit(hrs, level, 1);          % p(1) = fill rate in % per hour
rate  = p(1);
if rate > 0.05
    eta = (100 - level(end)) / rate;
    fprintf('Fill rate %.2f %%/h, time to full: %.1f h\n', rate, eta);
else
    disp('Bin is not filling (or data too flat).');
end
