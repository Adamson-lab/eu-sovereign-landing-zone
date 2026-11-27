.PHONY: test demo gate-pass gate-fail evidence plan
test:
	python3 tests/test_gate.py
gate-pass:
	python3 tools/sovereignty_gate/gate.py tests/fixtures/compliant.json
gate-fail:
	-python3 tools/sovereignty_gate/gate.py tests/fixtures/violating.json --json build/results.json
demo: test gate-pass
	mkdir -p build
	-python3 tools/sovereignty_gate/gate.py tests/fixtures/violating.json --json build/results.json
	python3 tools/evidence/generate_evidence.py build/results.json build/evidence.md $$(git rev-parse --short HEAD 2>/dev/null || echo local)
	@echo "---- build/evidence.md ----"; cat build/evidence.md
plan:   ## real run against your tenant
	cd terraform/azure && terraform init && terraform plan -out=tfplan && terraform show -json tfplan > ../../build/plan.json
	python3 tools/sovereignty_gate/gate.py build/plan.json --strict --json build/results.json
