import requests
import time
import os
import sys
import json
import Modules.TokenGrab as TokenGrab
import Modules.utils as utils
import Modules.clock as clock

basepath = os.path.dirname(__file__)
configf = utils.configcheck(basepath)
statusjson = f'{basepath}/Statuses/profiles.json'

token = "" 
statusdata = ""


def tokenchoice():
    with open(configf) as f:
        config = json.load(f)
        token = config["LastSession"]["lastdiscordtoken"]
        uselasttokenchoice = input("Previous token found " + token + "\nuse last token? (yes/no) :\n")
        
        if utils.answerparse(uselasttokenchoice, "no"):
            config["LastSession"]["lastdiscordtoken"] = ""
                        
            with open("Config.json", "w") as cfgen:
                json.dump(config, cfgen, indent=4)
            utils.clear()
            token = TokenGrab.main()
            return token
            
        elif utils.answerparse(uselasttokenchoice, "yes"):
            utils.clear()
            #print("Previous token selected : "+token[0])
            return token
        else:
            utils.clear()
            print("Invalid choice, please try again")
            tokenchoice()

def tokenload():
    with open(configf) as f:
        config = json.load(f)
        if config["LastSession"]["lastdiscordtoken"] == "":
            
            token = TokenGrab.main()
            config["LastSession"]["lastdiscordtoken"] = token

            with open("Config.json", "w") as cfgen:
                json.dump(config, cfgen, indent=4)
            return token
        else:
            token = tokenchoice()
            return token

def ChangeStatus(message, emoji_name, emoji_id, token):
    header = { 
        "authorization": token
    }

    jsonData = {
        #"status": status,
        "custom_status": {
            "text": message,
            "emoji_name": emoji_name,
            "emoji_id": emoji_id
    }}
    



    try:
        request = requests.patch("https://discord.com/api/v9/users/@me/settings", headers=header, json=jsonData)
    except Exception as e:
        print(f"Error reading or encoding image: {e}")
        pass



def StatusCycle(token):
    with open(statusjson, encoding="utf-8") as f:
        statuses = json.load(f)
        cyclelist = utils.gettopjson(statuses)


        utils.clear()
        print("Select profile -")
        profilecount = 0
        for profile in cyclelist:
            profilecount = profilecount+1
            print(str(profilecount)+". "+profile)
        profileselectioninput = input("What profile cycle would you like? (Input name)\n")
        utils.clear()
        profileselected = False

        for profile in cyclelist:
            if utils.answerparse(profileselectioninput, profile):
                print(profile + " selected\n")
                profileselected = True
                break
        
        
        if profileselected:
            confirmation = input("Would you like to run "+profile+"? (yes/no)\n")
            if utils.answerparse(confirmation, "yes"):
                runcycle = True
            else:
                runcycle = False
                StatusCycle(token)
            utils.clear()

            print(statuses[profile])

            if profile == "24hourclock":
                while runcycle == True:
                    for currentstatusdata in statuses[profile].values():
                        print(currentstatusdata["status"])
                        
                        # status, message, emoji_name, emoji_id, token
                        # dnd, idle, online
                        statustime, HourEmoji = clock.main()

                        ChangeStatus(statustime, HourEmoji, None, token)
                        time.sleep(10)

            else:
                while runcycle == True:
                    for currentstatusdata in statuses[profile].values():
                        #print(currentstatusdata["status"])

                        # status, message, emoji_name, emoji_id, token
                        try:
                            ChangeStatus(currentstatusdata["status"], currentstatusdata["emojiname"], currentstatusdata["emojiid"], token)
                        except:
                            try:
                                ChangeStatus(currentstatusdata["status"], currentstatusdata["emojiname"], None, token)
                            except:
                                ChangeStatus(currentstatusdata["status"], None, None, token)
                        time.sleep(utils.minimumset(currentstatusdata["delay"], 3))

        else:
            print("Not valid option, please input a new one\n")
            StatusCycle(token)

        
            
        
def stopcycle():
    exit = input("type \"stop\" or \"change\" whenever to prompt exit or change profiles\n")

    if utils.answerparse(exit, "stop"):
        print("stopping now")
    elif utils.answerparse(exit, "change"):
        print("changing now")
        StatusCycle()
    else:
        print("not valid")
        stopcycle()




def main():
    utils.clear()

    token = tokenload()
    token = str(token)

    StatusCycle(token)

    
        
if __name__ == '__main__':
    main()