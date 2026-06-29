'''find all instances in your private subnet that do not implement the Environment tag, 
and terminate them (i.e., a “tag-or-terminate” policy)
'''
#The AWS PHP call Ec2::terminateInstances() can terminate instances

#use the describeInstances() method, a filter to find all instances that have the Environment tag defined, regardless of the tag’s value. 
#It stores all of the instance IDs that it finds in a hash table.

#examines all instances within your subnet and compares them to the list of instances that are 
# tagged with the Environment tag. If an instance is not in the tagged list, 
# then its instance ID is added to a list of instances to terminate.

# These lines use the list of non-compliant instance IDs as an argument to the terminateInstances method.


import argparse
import boto3
  
# Default values, same as the PHP file
region = "us-east-1"
subnet_id = ""
profile = "default"  # Only needed if not using IAM roles

# Parse command-line arguments
parser = argparse.ArgumentParser(description="Stops all EC2 instances in a specific subnet that do not have the \"Environment\" tag.")
parser.add_argument("-region", help="The AWS region to use", default=region)
parser.add_argument("-subnetid", help="The subnet ID to filter instances", required=True)
args = parser.parse_args()

region = args.region
subnet_id = args.subnetid

def main():
    # Initialize the EC2 client
    session = boto3.Session(profile_name=profile)
    ec2 = session.client("ec2", region_name=region)

    # Use the describe instances paginator to fetch all instances with the "Environment" tag
    good_instances = set()
    paginator = ec2.get_paginator('describe_instances') # TODO: Get a paginator that describes instances
    #response = ec2.describe_instances()
    '''
    differences between AWS CLI and Boto3 Paginator:
    #AWS CLI: automatically handles pagination for you behind the scenes, showing you all results at once in your terminal
    #why: ec2.describe_instances() only returns first page of results (up to 1000 instances)
    #if you have more instances, you must use Paginator to auto loop through and fetch remaining pages
    '''

    # Filter for instances with the "Environment" tag
    tag_filter = [{"Name": "tag-key", "Values": ["Environment"]}] #customizes pagination
    for page in paginator.paginate(Filters=tag_filter): #paginate() method 
        for reservation in page["Reservations"]:
            for instance in reservation["Instances"]:
                instance_id = instance["InstanceId"] # TODO: Get the instance's ID
                good_instances.add(instance_id)
    # ^-- This automatically loops through every single page of your instances

#so it looks like paginator.paginate() = list of many pages, inide have list of (one feature is "Reservations"), inside have list of (one feature is "Instances"), inside have list of (one feature is InstanceId)
# paginator[page]["Reservations"]["Instances"]["InstanceId"]

    # Use the paginator to fetch all instances in the specified subnet
    stop_instances = set()
    subnet_filter = [{"Name": "subnet-id", "Values": [subnet_id]}]
    for page in paginator.paginate(Filters=subnet_filter):
        for reservation in page["Reservations"]:
            for instance in reservation["Instances"]:
                instance_id = instance["InstanceId"] # TODO: Get the instance's ID
                print(f"Checking {instance_id}")
                if instance_id not in good_instances: # TODO: The condition when an instance should be added to the list of instances to stop
                    #if that instance in subnet is not a good instance (no Environment tag)
                    stop_instances.add(instance_id)

    # Stop instances without the "Environment" tag
    if stop_instances: #is not null
        print("Stopping instances...")
        ec2.stop_instances(InstanceIds=list(stop_instances)) # TODO: **Stop**, not terminate, the instances
        #without list(), error appears because it accepts list as argument, but not set (stop_instances is a set)
        #stop_instances() is a method from boto3.client
        print("Instances stopped.")
    else:
        print("No instances to stop.")
      
# Run main
if __name__ == "__main__":
    main()
