.PHONY: test eval web deploy-cloudrun deploy-agent-engine

test:
	pytest tests/test_tools_and_schemas.py tests/test_guardrails_and_pii.py -v

eval:
	adk eval sf_stairway_agent tests/eval_data/golden.evalset.json \
		--config_file_path tests/eval_data/test_config.json

web:
	adk web --trace_to_cloud --session_service_uri="$$SESSION_DATABASE_URL" .

deploy-cloudrun:
	adk deploy cloud_run \
		--project="$$GOOGLE_CLOUD_PROJECT" \
		--region="$$GOOGLE_CLOUD_LOCATION" \
		--service_name=sf-stairway-walks-agent \
		--trace_to_cloud \
		sf_stairway_agent

deploy-agent-engine:
	adk deploy agent_engine \
		--project="$$GOOGLE_CLOUD_PROJECT" \
		--region="$$GOOGLE_CLOUD_LOCATION" \
		--trace_to_cloud \
		sf_stairway_agent
