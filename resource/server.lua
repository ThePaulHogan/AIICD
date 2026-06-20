local filename = GetResourcePath(GetCurrentResourceName()) .. "/vulcan.csv"

local function saveToCSV(row)
    local file = io.open(filename, "a")
    if not file then
        print("Error: could not open " .. filename)
        return
    end
    file:write(table.concat(row, ",") .. "\n")
    file:close()
end

local headerWritten = false
local function ensureHeader(samplesPerWin)
    if headerWritten then return end

    local cols = {}
    for i=1,samplesPerWin do
        cols[#cols+1] = ("mouseX_%d"):format(i)
        cols[#cols+1] = ("mouseY_%d"):format(i)
        cols[#cols+1] = ("clicked_%d"):format(i)
    end

    local M = math.max(0, samplesPerWin - 1)

    for i=1,M do cols[#cols+1] = ("dx_%d"):format(i) end
    for i=1,M do cols[#cols+1] = ("dy_%d"):format(i) end
    for i=1,M do cols[#cols+1] = ("speed_%d"):format(i) end
    for i=1,M do cols[#cols+1] = ("dir_sin_%d"):format(i) end
    for i=1,M do cols[#cols+1] = ("dir_cos_%d"):format(i) end

    for i=1,math.max(0, M-1) do cols[#cols+1] = ("jerk_%d"):format(i) end
    for i=1,M do cols[#cols+1] = ("ang_delta_%d"):format(i) end
    for i=1,M do cols[#cols+1] = ("click_delta_%d"):format(i) end
    for i=1,M do cols[#cols+1] = ("motion_mask_%d"):format(i) end

    local feats = {
        "dx_mean","dx_std","dx_max","dx_abs_mean","dx_zero_cross","dx_reversals",
        "dy_mean","dy_std","dy_max","dy_abs_mean","dy_zero_cross","dy_reversals",
        "spd_mean","spd_std","spd_p90","spd_max",
        "jerk_mean","jerk_p90","jerk_max",
        "ang_abs_mean","ang_abs_p90","ang_spikes",
        "corr_dx_dy",
        "clicks","click_rate_hz","click_int_mean","click_int_std","click_burst_ratio",
        "aim_pre_fire_ratio","microcorr_rate","overshoot_ratio",
        "label","menuType"
    }
    for _,n in ipairs(feats) do cols[#cols+1] = n end

    local f = io.open(filename, "a+")
    if not f then
        print("Error: could not open " .. filename .. " for header")
        return
    end
    local sz = f:seek("end")
    if sz == 0 then
        f:write(table.concat(cols, ",") .. "\n")
        print("Vulcan: header written")
    end
    f:close()
    headerWritten = true
end


local function clampAnglePi(a)
    while a >  math.pi do a = a - 2*math.pi end
    while a < -math.pi do a = a + 2*math.pi end
    return a
end

local function percentile(sorted_arr, p)
    if #sorted_arr == 0 then return 0 end
    local idx = math.max(1, math.min(#sorted_arr, math.floor(p * #sorted_arr + 0.5)))
    return sorted_arr[idx]
end

local function stats(arr)
    local n = #arr
    if n == 0 then return 0,0,0,0 end
    local s, s2, mx = 0,0,arr[1]
    for i=1,n do
        local v = arr[i]
        s = s + v
        s2 = s2 + v*v
        if v > mx then mx = v end
    end
    local mean = s / n
    local var = (s2 / n) - mean*mean
    if var < 0 then var = 0 end
    local std = math.sqrt(var)
    return mean, std, mx, n
end

local function absStats(arr)
    local tmp = {}
    for i=1,#arr do tmp[i] = math.abs(arr[i]) end
    local mean, std, mx = stats(tmp)
    table.sort(tmp)
    return mean, std, mx, percentile(tmp, 0.90)
end

local function zeroCrossings(arr)
    local cnt = 0
    for i=2,#arr do
        if arr[i-1] ~= 0 and (arr[i-1] > 0) ~= (arr[i] > 0) then
            cnt = cnt + 1
        end
    end
    return cnt
end

local function reversals(arr)
    local cnt = 0
    for i=2,#arr do
        if arr[i-1] * arr[i] < 0 then cnt = cnt + 1 end
    end
    return cnt
end

local function correlation(a, b)
    local n = math.min(#a, #b)
    if n == 0 then return 0 end
    local sa,sb,saa,sbb,sab = 0,0,0,0,0
    for i=1,n do
        local x,y=a[i],b[i]
        sa, sb = sa+x, sb+y
        saa, sbb = saa+x*x, sbb+y*y
        sab = sab + x*y
    end
    local mx, my = sa/n, sb/n
    local vx = math.max(1e-9, saa/n - mx*mx)
    local vy = math.max(1e-9, sbb/n - my*my)
    return (sab/n - mx*my) / math.sqrt(vx*vy)
end

local function engineerFeatures(points, dt_ms)
    local N = #points
    if N < 3 then return nil, nil, "too few points" end
    local dt = (dt_ms or 100) / 1000.0
    local dx, dy, speed, dir_sin, dir_cos, ang_delta, jerk, click_delta, motion_mask = {},{},{},{},{},{},{},{},{}
    local prev_v, prev_ax, prev_ay = nil, nil, nil
    local clicks, clickIdx = 0, {}

    for i=1,N do
        local c = points[i].clicked or points[i][3] or 0
        if c == 1 then
            clicks = clicks + 1
            clickIdx[#clickIdx+1] = i
        end
    end

    for i=2,N do
        local x1,y1 = points[i-1].x or points[i-1][1], points[i-1].y or points[i-1][2]
        local x2,y2 = points[i].x   or points[i][1],   points[i].y   or points[i][2]
        local ddx, ddy = (x2 - x1), (y2 - y1)

        dx[#dx+1], dy[#dy+1] = ddx, ddy

        local v = math.sqrt(ddx*ddx + ddy*ddy) / dt
        speed[#speed+1] = v

        local a = math.atan(ddy, ddx) -- Lua 5.4
        dir_sin[#dir_sin+1], dir_cos[#dir_cos+1] = math.sin(a), math.cos(a)

        if prev_ax ~= nil and prev_ay ~= nil then
            local aprev = math.atan(prev_ay, prev_ax)
            local da = clampAnglePi(a - aprev)
            ang_delta[#ang_delta+1] = da
        else
            ang_delta[#ang_delta+1] = 0
        end
        prev_ax, prev_ay = ddx, ddy

        if prev_v ~= nil then
            jerk[#jerk+1] = (v - prev_v) / dt
        end
        prev_v = v

        local clickedNow = (points[i].clicked or points[i][3] or 0) == 1 and 1 or 0
        click_delta[#click_delta+1] = clickedNow

        local MOTION_THRESH = 0.5  -- tweak as needed
        local moving = (math.abs(ddx) > MOTION_THRESH or math.abs(ddy) > MOTION_THRESH) and 1 or 0
        motion_mask[#motion_mask+1] = moving
    end

    local spd_copy = {}
    for i=1,#speed do spd_copy[i] = speed[i] end
    table.sort(spd_copy)
    local spd_mean, spd_std, spd_max = stats(speed)
    local spd_p90 = percentile(spd_copy, 0.90)

    local jerk_copy = {}
    for i=1,#jerk do jerk_copy[i] = jerk[i] end
    table.sort(jerk_copy)
    local jerk_mean, jerk_std, jerk_max = stats(jerk)
    local jerk_p90 = percentile(jerk_copy, 0.90)

    local ang_abs = {}
    for i=1,#ang_delta do ang_abs[i] = math.abs(ang_delta[i]) end
    local ang_abs_copy = {}
    for i=1,#ang_abs do ang_abs_copy[i] = ang_abs[i] end
    table.sort(ang_abs_copy)
    local ang_abs_mean, _, _ = stats(ang_abs)
    local ang_abs_p90 = percentile(ang_abs_copy, 0.90)
    local ang_spikes = 0
    for i=1,#ang_abs do if ang_abs[i] > (30*math.pi/180) then ang_spikes = ang_spikes + 1 end end

    local dx_mean, dx_std, dx_max = stats(dx)
    local dx_abs_mean = (function() local m=({absStats(dx)})[1]; return m end)()
    local dy_mean, dy_std, dy_max = stats(dy)
    local dy_abs_mean = (function() local m=({absStats(dy)})[1]; return m end)()

    local corr_xy = correlation(dx, dy)
    local dx_zero = zeroCrossings(dx)
    local dx_rev  = reversals(dx)
    local dy_zero = zeroCrossings(dy)
    local dy_rev  = reversals(dy)

    local click_int = {}
    for i=2,#clickIdx do
        click_int[#click_int+1] = (clickIdx[i] - clickIdx[i-1]) * dt
    end
    local ci_mean, ci_std = stats(click_int)
    local click_rate_hz = (#clickIdx) / (N*dt)
    local burst = 0
    for i=1,#click_int do if click_int[i] < 0.150 then burst = burst + 1 end end

    local click_burst_ratio = (#click_int > 0) and (burst / #click_int) or 0
    local pre_count, pre_high = 0, 0
    local v_thresh = spd_p90
    for _,idx in ipairs(clickIdx) do
        local s0 = math.max(1, idx - math.floor(0.30/dt))
        local s1 = math.max(1, idx - math.floor(0.10/dt))
        for k=s0, s1 do
            pre_count = pre_count + 1
            local v = speed[k] or 0
            if v > v_thresh then pre_high = pre_high + 1 end
        end
    end

    local aim_pre_fire_ratio = (pre_count > 0) and (pre_high / pre_count) or 0
    local microcorr = 0
    for i=2,#dx do
        local s1, s2 = dx[i-1], dx[i]
        if s1 ~= 0 and s2 ~= 0 and (s1 > 0) ~= (s2 > 0) and math.abs(s1) < 2 and math.abs(s2) < 2 then
            microcorr = microcorr + 1
        end
    end

    local microcorr_rate = microcorr / math.max(1, (#dx-1))
    local overshoot_ratio = 0
    do
        local peak_i, peak_v = 1, 0
        for i=1,#speed do if speed[i] > peak_v then peak_v = speed[i]; peak_i = i end end
        for j=peak_i+1, math.min(#dx, peak_i+5) do
            if j>1 and (dx[j-1]*dx[j] < 0 or dy[j-1]*dy[j] < 0) then overshoot_ratio = 1 else overshoot_ratio = 0; break end
        end
    end

    local step_cols = {}
    local function pushf(v) step_cols[#step_cols+1] = string.format("%.6f", v) end
    local function pushi(v) step_cols[#step_cols+1] = tostring(v) end
    for i=1,#dx do pushf(dx[i]) end
    for i=1,#dy do pushf(dy[i]) end
    for i=1,#speed do pushf(speed[i]) end
    for i=1,#dir_sin do pushf(dir_sin[i]) end
    for i=1,#dir_cos do pushf(dir_cos[i]) end
    for i=1,#jerk do pushf(jerk[i]) end
    for i=1,#ang_delta do pushf(ang_delta[i]) end
    for i=1,#click_delta do pushi(click_delta[i]) end
    for i=1,#motion_mask  do pushi(motion_mask[i])  end

    local summary_feats = {
        string.format("%.6f", dx_mean), string.format("%.6f", dx_std), string.format("%.6f", dx_max),
        string.format("%.6f", dx_abs_mean),
        tostring(dx_zero), tostring(dx_rev),
        string.format("%.6f", dy_mean), string.format("%.6f", dy_std), string.format("%.6f", dy_max),
        string.format("%.6f", dy_abs_mean),
        tostring(dy_zero), tostring(dy_rev),
        string.format("%.6f", spd_mean), string.format("%.6f", spd_std),
        string.format("%.6f", spd_p90), string.format("%.6f", spd_max),
        string.format("%.6f", jerk_mean), string.format("%.6f", jerk_p90), string.format("%.6f", jerk_max),
        string.format("%.6f", ang_abs_mean), string.format("%.6f", ang_abs_p90), tostring(ang_spikes),
        string.format("%.6f", corr_xy),
        tostring(#clickIdx),
        string.format("%.6f", click_rate_hz),
        string.format("%.6f", ci_mean), string.format("%.6f", ci_std),
        string.format("%.6f", click_burst_ratio),
        string.format("%.6f", aim_pre_fire_ratio),
        string.format("%.6f", microcorr_rate),
        string.format("%.6f", overshoot_ratio),
    }

    return step_cols, summary_feats
end

local function flattenRaw(points)
    local out = {}
    for i=1,#points do
        local p = points[i]
        local x = p.x or p[1]; local y = p.y or p[2]; local c = p.clicked or p[3]
        out[#out+1] = tostring(x or 0)
        out[#out+1] = tostring(y or 0)
        out[#out+1] = tostring(c or 0)
    end
    return out
end

local function postScore(player, sampleFeatures)
    PerformHttpRequest(
        "http://127.0.0.1:8001/score",
        function(status, body, headers, err)
            if status == 200 then
                local res = json.decode(body)
                if res.prob_cheat ~= nil and res.prob_cheat > 0.6 and tostring(res.label) == "1" then
                    print('^1[AIICD] ^0Player ' .. player .. ' flagged for cheating with probability ' .. tostring(res.prob_cheat) .. ' (label: ' .. tostring(res.label) .. ')')
                    --DropPlayer(player, "[AIICD] Eulen Detected") -- Enable only if wanting to kick players immediately upon detection. Use with caution.
                else
                    --print('^1[AIICD] ^0Player ' .. player .. ' clean last check.')
                end
                -- res.prob_cheat, res.label
            else
                print("Score error: " .. tostring(status) .. " " .. tostring(body) .. " " .. tostring(err))
            end
        end,
        "POST",
        json.encode({ features = sampleFeatures }),
        { ["Content-Type"] = "application/json" }
    )
end


RegisterNetEvent("_snt:vulcan:internalData")
AddEventHandler("_snt:vulcan:internalData", function(vulcanData, menuType, usingCheat)
    print("Vulcan Internal Data Received from Client (" .. source .. ") " .. tostring(#vulcanData) .. " samples, cheat_used=" .. tostring(menuType))
    local src = source
    CreateThread(function()
        if type(vulcanData) ~= "table" or #vulcanData < 3 then
            print("Vulcan: bad data")
            return
        end

        ensureHeader(#vulcanData)

        local raw = flattenRaw(vulcanData)
        local step_cols, summary_feats, err = engineerFeatures(vulcanData, 100)
        if not step_cols then
            print("Vulcan feature error: " .. tostring(summary_feats or err))
            return
        end

        local label = "0"
        if usingCheat then
            label = "1"
        end

        local row = {}
        for i=1,#raw do row[#row+1] = raw[i] end
        for i=1,#step_cols do row[#row+1] = step_cols[i] end
        for i=1,#summary_feats do 
            if summary_feats[i] == nil then
                summary_feats[i] = "0"
            end
            row[#row+1] = summary_feats[i] 
        end
        row[#row+1] = label
        row[#row+1] = menuType

        saveToCSV(row)
    end)
end)

RegisterNetEvent("_snt:vulcan:detectionTesting")
AddEventHandler("_snt:vulcan:detectionTesting", function(vulcanData)
    print("Vulcan Detection Testing Data Received from Client (" .. source .. ") " .. tostring(#vulcanData) .. " samples")
    local src = source
    CreateThread(function()
        if type(vulcanData) ~= "table" or #vulcanData < 3 then
            print("Vulcan: bad data")
            return
        end

        ensureHeader(#vulcanData)

        local raw = flattenRaw(vulcanData)
        local step_cols, summary_feats, err = engineerFeatures(vulcanData, 100)
        if not step_cols then
            print("Vulcan feature error: " .. tostring(summary_feats or err))
            return
        end

        local featureMap = {}
        local N = #vulcanData
        local M = math.max(0, N - 1)

        for i = 1, N do
            local base = (i - 1) * 3
            featureMap[("mouseX_%d"):format(i)] = tonumber(raw[base + 1]) or 0
            featureMap[("mouseY_%d"):format(i)] = tonumber(raw[base + 2]) or 0
            featureMap[("clicked_%d"):format(i)] = tonumber(raw[base + 3]) or 0
        end

        local cursor = 1
        local function take(n)
            local t = {}
            for i=1,n do t[i] = tonumber(step_cols[cursor]) or 0; cursor = cursor + 1 end
            return t
        end
        local dx          = take(M)
        local dy          = take(M)
        local speed       = take(M)
        local dir_sin     = take(M)
        local dir_cos     = take(M)
        local jerk        = take(math.max(0, M-1))
        local ang_delta   = take(M)
        local click_delta = take(M)

        local motion_mask = {}
        if cursor <= #step_cols then
            motion_mask = take(M)
        end


        for i=1,M do featureMap[("dx_%d"):format(i)]        = dx[i] end
        for i=1,M do featureMap[("dy_%d"):format(i)]        = dy[i] end
        for i=1,M do featureMap[("speed_%d"):format(i)]     = speed[i] end
        for i=1,M do featureMap[("dir_sin_%d"):format(i)]   = dir_sin[i] end
        for i=1,M do featureMap[("dir_cos_%d"):format(i)]   = dir_cos[i] end
        for i=1,math.max(0, M-1) do featureMap[("jerk_%d"):format(i)]      = jerk[i] end
        for i=1,M do featureMap[("ang_delta_%d"):format(i)] = ang_delta[i] end
        for i=1,M do featureMap[("click_delta_%d"):format(i)] = click_delta[i] end
        if #motion_mask == M then
            for i=1,M do featureMap[("motion_mask_%d"):format(i)] = motion_mask[i] end
        end

        local summaryNames = {
            "dx_mean","dx_std","dx_max","dx_abs_mean","dx_zero_cross","dx_reversals",
            "dy_mean","dy_std","dy_max","dy_abs_mean","dy_zero_cross","dy_reversals",
            "spd_mean","spd_std","spd_p90","spd_max",
            "jerk_mean","jerk_p90","jerk_max",
            "ang_abs_mean","ang_abs_p90","ang_spikes",
            "corr_dx_dy",
            "clicks","click_rate_hz","click_int_mean","click_int_std","click_burst_ratio",
            "aim_pre_fire_ratio","microcorr_rate","overshoot_ratio"
        }
        for i, name in ipairs(summaryNames) do
            featureMap[name] = tonumber(summary_feats[i]) or 0.0
        end

        postScore(src, featureMap)
    end)
end)
