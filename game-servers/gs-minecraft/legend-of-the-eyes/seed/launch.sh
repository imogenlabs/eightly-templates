#!/bin/bash

set -x

cd /data

ID=102
VER=6559

if [[ -n "$EULA" && "$EULA" != "false" ]]; then
	echo "eula=true" > eula.txt
else
	echo "You must accept the EULA in the container settings."
	exit 9
fi

if ! [[ -f serverinstall_${ID}_${VER} ]]; then
  rm -f serverinstall_${ID}* forge-*.jar run.sh start.sh
  curl -fLo serverinstall_${ID}_${VER} https://api.feed-the-beast.com/v1/modpacks/public/modpack/${ID}/${VER}/server/linux || { rm -f serverinstall_${ID}_${VER}; exit 1; }
  chmod +x serverinstall_${ID}_${VER}
  ./serverinstall_${ID}_${VER} -dir /data -no-java -auto -force || { rm -f serverinstall_${ID}_${VER}; exit 1; }
fi

if [[ -n "$MOTD" ]]; then
    sed -i "/motd\s*=/ c motd=$MOTD" /data/server.properties
fi
if [[ -n "$LEVEL" ]]; then
    sed -i "/level-name\s*=/ c level-name=$LEVEL" /data/server.properties
fi
if [[ -n "$OPS" ]]; then
    echo $OPS | awk -v RS=, '{print}' > ops.txt
fi
if [[ -n "$ALLOWLIST" ]]; then
    echo $ALLOWLIST | awk -v RS=, '{print}' > white-list.txt
fi

sed -i 's/server-port.*/server-port=25565/g' server.properties

# This pack is a Fabric pack: the installer leaves fabric-server-launch.jar and no forge jar, which
# the image's own script looks for. Start the Fabric launcher directly with the heap set here.
if [[ -f fabric-server-launch.jar ]]; then
  exec java -server $JVM_OPTS -jar fabric-server-launch.jar nogui
fi

[[ -f run.sh ]] && chmod 755 run.sh
[[ -f start.sh ]] && chmod 755 start.sh
if [[ -f run.sh || -f start.sh ]]; then
  if [[ -f user_jvm_args.txt ]]; then
    echo $JVM_OPTS > user_jvm_args.txt
  fi
  [[ -f run.sh ]] && exec ./run.sh || exec ./start.sh
else
  FORGE_JAR=$(ls forge-*.jar | grep -v installer | head -1)
  exec java -server -XX:+UseG1GC -XX:+UnlockExperimentalVMOptions -Dfml.queryResult=confirm $JVM_OPTS -jar $FORGE_JAR nogui
fi
