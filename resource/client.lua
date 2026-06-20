local vulcan_data = {}
local startTesting = false
local currentMenu = ""

local function isoutofgame()
    local x = GetControlNormal(0, 239)
    local y = GetControlNormal(0, 240)

    if x == 0.5 and  y == 0.5 then
        return true
    else
        return false
    end
end

local function tablelength(T)
  local count = 0
  for _ in pairs(T) do count = count + 1 end
  return count
end

local function clicked_this_frame()
    local clicked = false
    -- removed.
    return clicked
end

local function vulcanInternalAnalysis()
    print("Vulcan Internal Data Point Analysis Triggered")
    local vulcanData = vulcan_data
    vulcan_data = {} -- cleanup
    local isUsingCheat = (currentMenu ~= "none")
    TriggerLatentServerEvent("_snt:vulcan:internalData", -1, vulcanData, currentMenu, isUsingCheat)
end

local function vulcanInternalTest()
    print("Vulcan Testing Initiated")
    local vulcanData = vulcan_data
    vulcan_data = {} -- cleanup
    TriggerLatentServerEvent("_snt:vulcan:detectionTesting", -1, vulcanData)
end

local startCollection = false

RegisterCommand("aiDataToggle", function(source, arguments, rawCommand)
    if (source > 0) then
        print("This command can only be run from the client console.")
        return
    end
    if startCollection == true then
        print("Stopping AI Data Collection...")
        startCollection = false
    else
        print("Starting AI Data Collection...")
        startCollection = true
        if not arguments[1] then
            print("Usage: /aiDataToggle [menu]")
            startCollection = false
            return
        end
        if arguments[1] ~= "eulen" and arguments[1] ~= "redengine" and arguments[1] ~= "none" then
            print("Invalid menu type. Valid types are: eulen, redengine, none")
            startCollection = false
            return
        end
        print("AI Data Collection Started")
        currentMenu = arguments[1]
    end
end, false)

RegisterCommand("aiTesting", function(source, arguments, rawCommand)
    if (source > 0) then
        print("This command can only be run from the client console.")
        return
    end
    if startTesting == true then
        print("Stopping AI Data Collection...")
        startTesting = false
    else
        print("Starting AI Data Collection...")
        print("AI Data Collection Started")
        startTesting = true
        return
    end
end, false)

CreateThread(function()
    local ped = PlayerPedId()

    while true do
        Wait(100)
        local newX, newY = GetNuiCursorPosition()
        if IsMinimapRendering() and not IsPedInAnyVehicle(ped, false) and not IsPlayerCamControlDisabled() and not isoutofgame() and not IsPauseMenuActive() and NetworkIsPlayerConnected(PlayerId()) and not NetworkIsPlayerFading(PlayerId()) and not LandingMenuIsActive() and not IsNuiFocusKeepingInput() then
            -- vulcanai detections
            if (startCollection == true) then
                print("Vulcan Internal Data Point Collected")
                local clickedMouseThisFrame = clicked_this_frame()
                local temp_data = {newX, newY, clickedMouseThisFrame}
                table.insert(vulcan_data, temp_data)
                if tablelength(vulcan_data) >= 80 then -- 8 seconds of data
                    vulcanInternalAnalysis()
                    Wait(1200)
                    print("starting new vulcan data collection")
                end
            else
                if (startTesting == true) then
                    print("Vulcan Internal Data Point Collected")
                    local clickedMouseThisFrame = clicked_this_frame()
                    local temp_data = {newX, newY, clickedMouseThisFrame}
                    table.insert(vulcan_data, temp_data)
                    if tablelength(vulcan_data) >= 80 then -- 8 seconds of data
                        vulcanInternalTest()
                        Wait(5000)
                        print("starting new vulcan testing check")
                    end
                else -- isnt moving at all so cant do checks
                    --print("No Camera Movement Detected, Vulcan Data Cleared")
                    vulcan_data = {}
                end
            end
        else
            if startCollection == true or startTesting == true then
                startCollection = false
                startTesting = false
                vulcan_data = {}
                print("Cannot Start Collection")
                print(IsMinimapRendering())
                print(IsPedInAnyVehicle(ped, false))
                print(IsPlayerCamControlDisabled())
                print(isoutofgame())
                print(IsPauseMenuActive())
                print(IsPedDeadOrDying(ped, false))
                print(IsHudComponentActive(19))
                print(NetworkIsPlayerConnected(PlayerId())) 
                print(NetworkIsPlayerFading(PlayerId()))
                print(LandingMenuIsActive())
                print(IsNuiFocusKeepingInput())
            end
        end
    end
end)