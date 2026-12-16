import os
import yaml
import json

def validate_skill():
    skill_dir = "skills/popperian-sre"
    skill_file = os.path.join(skill_dir, "SKILL.md")
    
    assert os.path.exists(skill_file), "SKILL.md is missing."
    assert os.path.exists(os.path.join(skill_dir, "scripts")), "scripts directory is missing."
    
    with open(skill_file, "r") as f:
        content = f.read()
        
    # Extract YAML frontmatter
    if content.startswith("---"):
        parts = content.split("---", 2)
        frontmatter = parts[1]
        data = yaml.safe_load(frontmatter)
        
        assert "name" in data, "name missing from frontmatter"
        assert "description" in data, "description missing from frontmatter"
        
        assert data["name"] == "popperian-sre", "incorrect skill name"
        print("Skill validation passed: SKILL.md parses correctly.")
        
        report = {
            "validation_tool": "popperian_custom_validator",
            "version": "1.0",
            "valid": True,
            "metadata_parsed": data
        }
        os.makedirs("artifacts/skill-validation", exist_ok=True)
        with open("artifacts/skill-validation/report.json", "w") as rf:
            json.dump(report, rf, indent=2)
    else:
        raise ValueError("No YAML frontmatter found.")

if __name__ == "__main__":
    validate_skill()
