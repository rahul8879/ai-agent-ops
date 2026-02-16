# Work with the container (ai-agent)
docker ps                    # See running containers
docker logs ai-agent        # View logs
docker stop ai-agent        # Stop container
docker start ai-agent       # Start container
docker rm ai-agent          # Remove container
docker exec -it ai-agent bash  # Enter container

# Work with the image (ai-research-agent)
docker images               # See all images
docker build -t ai-research-agent .  # Build image
docker rmi ai-research-agent  # Remove image


# If you want to change the container name:

# Use a different name
docker run -d -p 8000:8000 --name my-custom-name --env-file .env ai-research-agent

# Or match it with the image name
docker run -d -p 8000:8000 --name ai-research-agent --env-file .env ai-research-agent
# Check what's currently running:
docker ps -a


# See IMAGES (templates stored on disk)
docker images
# Output:
# REPOSITORY           TAG       SIZE
# ai-research-agent   latest    500MB
# python              3.11      900MB

# See CONTAINERS (running instances)
docker ps
# Output:
# CONTAINER ID   IMAGE               NAMES
# abc123...      ai-research-agent   ai-agent

# See ALL containers (running + stopped)
docker ps -a
# Output:
# CONTAINER ID   IMAGE               STATUS       NAMES
# abc123...      ai-research-agent   Up 2 min     ai-agent
# def456...      ai-research-agent   Exited       old-agent