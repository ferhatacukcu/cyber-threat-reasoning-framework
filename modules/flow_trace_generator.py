# modules/flow_trace_generator.py - Attack-specific flow trace

import json

class FlowTraceGenerator:
    def __init__(self, ontology_path="data/ontology.json"):
        with open(ontology_path, "r", encoding="utf-8") as f:
            self.ontology = json.load(f)
        
        # Default flow templates per attack
        self.flow_templates = {
            "SQLi": ["input", "parser", "sql_engine", "db", "response"],
            "Blind_SQLi": ["input", "parser", "sql_engine", "db", "time_delay", "response"],
            "XSS": ["input", "html_encoder", "dom", "browser", "render"],
            "DOM_XSS": ["input", "dom_parser", "js_execution", "browser", "render"],
            "Path_Traversal": ["input", "path_join", "file_system", "read", "output"],
            "Command_Injection": ["input", "shell_parser", "os", "command", "output"],
            "Auth_Bypass": ["input", "auth_check", "token_parser", "role_resolution", "access"],
            "SSRF": ["input", "url_fetch", "internal_network", "metadata", "response"],
            "Log4j": ["input", "logger", "jndi_lookup", "ldap_request", "remote_class", "rce"],
            "Deserialization": ["input", "read_object", "gadget_chain", "rce"],
            "Unknown": ["input", "unknown", "output"]
        }
    
    def get_flow_trace(self, attack_type):
        """Attack type'a göre flow trace döndür"""
        return self.flow_templates.get(attack_type, self.flow_templates.get("Unknown", ["input", "unknown", "output"]))

if __name__ == "__main__":
    generator = FlowTraceGenerator()
    
    for attack in ["SQLi", "XSS", "Log4j", "SSRF", "Auth_Bypass"]:
        trace = generator.get_flow_trace(attack)
        print(f"{attack}: {' -> '.join(trace)}")
