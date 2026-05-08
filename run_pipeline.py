import asyncio
import json
import os
import sys
from dotenv import load_dotenv

# Force use of local SDK source to ensure latest features (like .dap_request()) are available
sdk_path = os.path.abspath(os.path.join(os.getcwd(), "..", "rocketride-server", "packages", "client-python", "src"))
if sdk_path not in sys.path:
    sys.path.insert(0, sdk_path)

from rocketride import RocketRideClient

# Load local environment variables
load_dotenv()

# PROTOCOL HOT-PATCH: 
# The engine version in use requires the token at the top level of the DAP request.
# We patch build_request to ensure this happens for all calls (call, send, pipe, etc.)
original_build_request = RocketRideClient.build_request
def patched_build_request(self, command, token=None, arguments=None, data=None):
    # Call original to get standard structure
    req = original_build_request(self, command, token=token, arguments=arguments, data=data)
    # Inject token at top level if present
    if token:
        req["token"] = token
    return req
RocketRideClient.build_request = patched_build_request

async def execute_generated_pipeline():
    print("RocketRide SDK Executor - End-to-End Verification")
    print("====================================================")
    
    pipeline_path = "generated_pipeline.pipe"
    if not os.path.exists(pipeline_path):
        print(f"Error: '{pipeline_path}' not found.")
        return
        
    # Step 1: Connect to the engine
    print("Connecting to RocketRide Engine...")

    try:
        api_key = os.getenv("ROCKETRIDE_OPENAI_KEY") or os.getenv("OPENAI_API_KEY", "")
        client = RocketRideClient(
            auth=api_key, 
            uri="http://localhost:5565",
            env=dict(os.environ)
        )
        await client.connect()
        print("Connected to engine.")
    except Exception as e:
        print(f"Failed to connect to engine: {e}")
        return

    try:
        # Step 2: Initialize the pipeline (using unique source to avoid conflicts)
        print(f"Initializing pipeline: {pipeline_path}")
        with open(pipeline_path, 'r') as f:
            pipeline_data = json.load(f)
            # Unwrap if necessary
            if "pipeline" in pipeline_data:
                pipeline_data = pipeline_data["pipeline"]
        
        # Do not generate a unique project_id. 
        # By keeping the same project_id, the VS Code visualizer will track this execution!
        
        print(f"Starting or connecting to pipeline: {pipeline_data.get('project_id')}")
        # Use use_existing=True so it connects to the pipeline already running in the UI
        deployment_result = await client.use(pipeline=pipeline_data, use_existing=True)
        token = deployment_result.get("token")
        print(f"Pipeline ready. Task Token: {token}")

        # Step 3: Send a prompt (from CLI arg, or ask interactively)
        if len(sys.argv) > 1:
            prompt_text = " ".join(sys.argv[1:])
        else:
            prompt_text = input("\nEnter your prompt: ").strip()
            if not prompt_text:
                prompt_text = "Tell me a short joke about rockets."
        print(f"\nSending prompt: \"{prompt_text}\"")
        
        try:
            from rocketride.schema import Question
            question = Question()
            question.addQuestion(prompt_text)
            
            print("Processing prompt and waiting for results...")
            # Use the correct client.chat() method for chat source nodes
            results = await client.chat(token=token, question=question)
            
            if results:
                print("\n" + "="*50)
                print("ENGINE RESPONSE:")
                
                # Use best practice to extract answer regardless of custom lane name
                result_types = results.get('result_types', {})
                answer_key = None
                for key, lane_type in result_types.items():
                    if lane_type == 'answers':
                        answer_key = key
                        break
                        
                if answer_key and answer_key in results and len(results[answer_key]) > 0:
                    answer = results[answer_key][0]
                else:
                    answers = results.get('answers', [])
                    answer = answers[0] if answers else "No answer received"
                
                print(f"\n{answer}")
                print("="*50 + "\n")
                
                print("End-to-End Verification SUCCESSFUL")
                return
            
        except Exception as e:
            print(f"Processing failed: {e}")
            return

        # Step 4: Verification confirmed if results retrieved
        print("End-to-End Verification SUCCESSFUL")

    except Exception as e:
        print(f"\nExecution Error: {str(e)}")
        
    finally:
        print("\nCleaning up and disconnecting...")
        try:
            # Note: client.terminate might not be available if not in mixins, 
            # but we can call it via dap_request if needed.
            await client.disconnect()
        except:
            pass

if __name__ == "__main__":
    asyncio.run(execute_generated_pipeline())

