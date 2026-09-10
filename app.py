"""
AutoMated Machine Builder - Web GUI
Flask-based web interface for managing LLM providers and running agentic design workflows.
"""

from flask import Flask, render_template_string, request, jsonify
from flask_cors import CORS
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from builder import MachineBuilder
from llm_client import LLMManager, create_llm_manager

app = Flask(__name__)
CORS(app)

# Global state
builders = {}
llm_manager = None

def get_llm_manager():
    """Get or create the global LLM manager"""
    global llm_manager
    if llm_manager is None:
        llm_manager = create_llm_manager()
    return llm_manager


HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AutoMated Machine Builder</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, sans-serif;
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            min-height: 100vh;
            color: #eee;
        }
        .container { max-width: 1400px; margin: 0 auto; padding: 20px; }
        header {
            text-align: center;
            padding: 30px 0;
            border-bottom: 1px solid rgba(255,255,255,0.1);
            margin-bottom: 30px;
        }
        h1 { font-size: 2.5em; background: linear-gradient(90deg, #00d9ff, #00ff88); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
        h2 { font-size: 1.5em; margin-bottom: 15px; color: #00d9ff; }
        h3 { font-size: 1.2em; margin-bottom: 10px; color: #00ff88; }
        
        .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(400px, 1fr)); gap: 20px; margin-bottom: 30px; }
        .card {
            background: rgba(255,255,255,0.05);
            border-radius: 12px;
            padding: 25px;
            border: 1px solid rgba(255,255,255,0.1);
            backdrop-filter: blur(10px);
        }
        .card:hover { border-color: rgba(0,217,255,0.3); }
        
        .status-indicator {
            display: inline-block;
            width: 12px;
            height: 12px;
            border-radius: 50%;
            margin-right: 8px;
        }
        .status-active { background: #00ff88; box-shadow: 0 0 10px #00ff88; }
        .status-available { background: #ffaa00; }
        .status-unavailable { background: #ff4444; }
        
        .toggle-switch {
            position: relative;
            width: 50px;
            height: 26px;
            background: #444;
            border-radius: 13px;
            cursor: pointer;
            transition: background 0.3s;
        }
        .toggle-switch.active { background: #00d9ff; }
        .toggle-switch::after {
            content: '';
            position: absolute;
            top: 3px;
            left: 3px;
            width: 20px;
            height: 20px;
            background: white;
            border-radius: 50%;
            transition: transform 0.3s;
        }
        .toggle-switch.active::after { transform: translateX(24px); }
        
        button {
            background: linear-gradient(90deg, #00d9ff, #00ff88);
            border: none;
            padding: 12px 24px;
            border-radius: 8px;
            color: #1a1a2e;
            font-weight: bold;
            cursor: pointer;
            transition: transform 0.2s, box-shadow 0.2s;
        }
        button:hover { transform: translateY(-2px); box-shadow: 0 5px 20px rgba(0,217,255,0.4); }
        button:disabled { opacity: 0.5; cursor: not-allowed; transform: none; }
        button.secondary { background: rgba(255,255,255,0.1); color: #eee; }
        button.secondary:hover { box-shadow: 0 5px 20px rgba(255,255,255,0.2); }
        
        input, select, textarea {
            width: 100%;
            padding: 10px 15px;
            border-radius: 8px;
            border: 1px solid rgba(255,255,255,0.2);
            background: rgba(0,0,0,0.3);
            color: #eee;
            font-size: 14px;
            margin-bottom: 10px;
        }
        input:focus, select:focus, textarea:focus {
            outline: none;
            border-color: #00d9ff;
        }
        label { display: block; margin-bottom: 5px; font-weight: 500; }
        
        .form-group { margin-bottom: 15px; }
        
        .log-output {
            background: #0a0a15;
            border-radius: 8px;
            padding: 15px;
            font-family: 'Courier New', monospace;
            font-size: 13px;
            max-height: 400px;
            overflow-y: auto;
            border: 1px solid rgba(255,255,255,0.1);
        }
        .log-entry { margin-bottom: 5px; padding: 5px; border-radius: 4px; }
        .log-info { color: #00d9ff; }
        .log-success { color: #00ff88; }
        .log-error { color: #ff4444; }
        .log-warning { color: #ffaa00; }
        
        .provider-card { position: relative; }
        .provider-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 15px; }
        .provider-name { font-size: 1.3em; font-weight: bold; }
        
        .skills-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; margin-top: 15px; }
        .skill-item {
            background: rgba(0,217,255,0.1);
            padding: 10px;
            border-radius: 6px;
            cursor: pointer;
            border: 1px solid transparent;
            transition: all 0.2s;
        }
        .skill-item:hover { border-color: #00d9ff; background: rgba(0,217,255,0.2); }
        .skill-item.active { background: rgba(0,217,255,0.3); border-color: #00d9ff; }
        
        .workflow-step {
            padding: 15px;
            margin-bottom: 10px;
            background: rgba(255,255,255,0.05);
            border-radius: 8px;
            border-left: 3px solid #444;
        }
        .workflow-step.completed { border-left-color: #00ff88; }
        .workflow-step.active { border-left-color: #00d9ff; background: rgba(0,217,255,0.1); }
        .workflow-step.failed { border-left-color: #ff4444; }
        
        .design-summary {
            background: rgba(0,0,0,0.3);
            padding: 15px;
            border-radius: 8px;
            margin-top: 15px;
        }
        .stat-row { display: flex; justify-content: space-between; padding: 8px 0; border-bottom: 1px solid rgba(255,255,255,0.1); }
        .stat-row:last-child { border-bottom: none; }
        .stat-label { color: #aaa; }
        .stat-value { font-weight: bold; color: #00ff88; }
        
        .tabs { display: flex; gap: 10px; margin-bottom: 20px; }
        .tab {
            padding: 10px 20px;
            background: rgba(255,255,255,0.05);
            border-radius: 8px;
            cursor: pointer;
            transition: all 0.2s;
        }
        .tab:hover { background: rgba(255,255,255,0.1); }
        .tab.active { background: linear-gradient(90deg, #00d9ff, #00ff88); color: #1a1a2e; }
        
        .hidden { display: none; }
        
        .loading {
            display: inline-block;
            width: 20px;
            height: 20px;
            border: 2px solid rgba(255,255,255,0.3);
            border-top-color: #00d9ff;
            border-radius: 50%;
            animation: spin 1s linear infinite;
        }
        @keyframes spin { to { transform: rotate(360deg); } }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>🤖 AutoMated Machine Builder</h1>
            <p style="color: #aaa; margin-top: 10px;">AI-Powered Machine Design & Manufacturing Platform</p>
        </header>
        
        <div class="tabs">
            <div class="tab active" data-tab="llm-settings">⚙️ LLM Settings</div>
            <div class="tab" data-tab="agentic-workflow">🔄 Agentic Workflow</div>
            <div class="tab" data-tab="design-view">📋 Design View</div>
        </div>
        
        <!-- LLM Settings Tab -->
        <div id="llm-settings" class="tab-content">
            <div class="grid">
                {% for provider in providers %}
                <div class="card provider-card">
                    <div class="provider-header">
                        <div>
                            <span class="status-indicator status-{{ provider.status }}"></span>
                            <span class="provider-name">{{ provider.name }}</span>
                        </div>
                        <div class="toggle-switch {{ 'active' if provider.active else '' }}" 
                             onclick="toggleProvider('{{ provider.key }}')"></div>
                    </div>
                    
                    <div class="form-group">
                        <label>Base URL</label>
                        <input type="text" id="{{ provider.key }}_url" value="{{ provider.base_url }}" 
                               onchange="updateSettings('{{ provider.key }}')">
                    </div>
                    
                    <div class="form-group">
                        <label>Model</label>
                        <select id="{{ provider.key }}_model" onchange="updateSettings('{{ provider.key }}')">
                            <option value="">Auto-detect</option>
                            {% for model in provider.models %}
                            <option value="{{ model }}" {{ 'selected' if model == provider.model else '' }}>{{ model }}</option>
                            {% endfor %}
                        </select>
                    </div>
                    
                    <div class="form-group">
                        <label>Temperature: <span id="{{ provider.key }}_temp_val">{{ provider.temperature }}</span></label>
                        <input type="range" id="{{ provider.key }}_temp" min="0" max="2" step="0.1" 
                               value="{{ provider.temperature }}" onchange="updateSettings('{{ provider.key }}')">
                    </div>
                    
                    <div class="form-group">
                        <label>Max Tokens: <span id="{{ provider.key }}_tokens_val">{{ provider.max_tokens }}</span></label>
                        <input type="range" id="{{ provider.key }}_tokens" min="100" max="8000" step="100" 
                               value="{{ provider.max_tokens }}" onchange="updateSettings('{{ provider.key }}')">
                    </div>
                    
                    <div style="margin-top: 15px;">
                        <button class="secondary" onclick="refreshModels('{{ provider.key }}')" 
                                {{ 'disabled' if provider.status != 'available' and provider.status != 'active' else '' }}>
                            🔄 Refresh Models
                        </button>
                    </div>
                </div>
                {% endfor %}
            </div>
        </div>
        
        <!-- Agentic Workflow Tab -->
        <div id="agentic-workflow" class="tab-content hidden">
            <div class="grid">
                <div class="card">
                    <h2>🎯 Define Application</h2>
                    <div class="form-group">
                        <label>Machine Type</label>
                        <select id="machine-type">
                            <option value="drone_manufacturing">Drone / Quadcopter</option>
                            <option value="cnc_machine">CNC Machine</option>
                            <option value="robotic_arm">Robotic Arm</option>
                            <option value="custom">Custom Design</option>
                        </select>
                    </div>
                    <div class="form-group">
                        <label>Application Description</label>
                        <textarea id="app-description" rows="3" placeholder="Describe what the machine should do..."></textarea>
                    </div>
                    <div class="form-group">
                        <label>Key Requirements</label>
                        <textarea id="requirements" rows="3" placeholder="- Maximum weight: X kg&#10;- Cost target: $X&#10;- Production volume: X units/day"></textarea>
                    </div>
                    <button onclick="runWorkflow('define_application')">🚀 Start Workflow</button>
                </div>
                
                <div class="card">
                    <h2>🛠️ Skills & Agents</h2>
                    <p style="color: #aaa; margin-bottom: 15px;">Select which AI agents to activate:</p>
                    <div class="skills-grid">
                        <div class="skill-item active" data-skill="concept">
                            <strong>🎨 Concept Generator</strong>
                            <div style="font-size: 12px; color: #aaa;">Creates initial design concepts</div>
                        </div>
                        <div class="skill-item active" data-skill="materials">
                            <strong>🔬 Material Selector</strong>
                            <div style="font-size: 12px; color: #aaa;">Optimizes material choices</div>
                        </div>
                        <div class="skill-item active" data-skill="manufacturing">
                            <strong>🏭 Manufacturing Planner</strong>
                            <div style="font-size: 12px; color: #aaa;">Plans production processes</div>
                        </div>
                        <div class="skill-item active" data-skill="simulation">
                            <strong>📊 Production Simulator</strong>
                            <div style="font-size: 12px; color: #aaa;">Simulates manufacturing line</div>
                        </div>
                        <div class="skill-item active" data-skill="validation">
                            <strong>✅ Design Validator</strong>
                            <div style="font-size: 12px; color: #aaa;">Validates design requirements</div>
                        </div>
                        <div class="skill-item" data-skill="optimization">
                            <strong>⚡ Optimizer</strong>
                            <div style="font-size: 12px; color: #aaa;">Optimizes for cost/weight</div>
                        </div>
                    </div>
                </div>
            </div>
            
            <div class="card">
                <h2>📜 Workflow Progress</h2>
                <div id="workflow-steps">
                    <div class="workflow-step" id="step-define">
                        <strong>1. Define Application</strong>
                        <div style="color: #aaa; font-size: 13px;">Specify machine requirements and constraints</div>
                    </div>
                    <div class="workflow-step" id="step-concept">
                        <strong>2. Generate Concept</strong>
                        <div style="color: #aaa; font-size: 13px;">Create initial design with components and assemblies</div>
                    </div>
                    <div class="workflow-step" id="step-materials">
                        <strong>3. Select Materials</strong>
                        <div style="color: #aaa; font-size: 13px;">Choose optimal materials for each component</div>
                    </div>
                    <div class="workflow-step" id="step-manufacturing">
                        <strong>4. Plan Manufacturing</strong>
                        <div style="color: #aaa; font-size: 13px;">Define production processes and workstations</div>
                    </div>
                    <div class="workflow-step" id="step-simulation">
                        <strong>5. Simulate Production</strong>
                        <div style="color: #aaa; font-size: 13px;">Run production simulation and analyze bottlenecks</div>
                    </div>
                    <div class="workflow-step" id="step-validation">
                        <strong>6. Validate Design</strong>
                        <div style="color: #aaa; font-size: 13px;">Verify all requirements are met</div>
                    </div>
                </div>
                <div id="log-output" class="log-output" style="margin-top: 20px;"></div>
            </div>
        </div>
        
        <!-- Design View Tab -->
        <div id="design-view" class="tab-content hidden">
            <div class="grid">
                <div class="card">
                    <h2>📊 Design Summary</h2>
                    <div id="design-summary">
                        <p style="color: #aaa;">No design loaded. Run a workflow to generate a design.</p>
                    </div>
                </div>
                
                <div class="card">
                    <h2>🏭 Production Line</h2>
                    <div id="production-line">
                        <p style="color: #aaa;">No production line configured.</p>
                    </div>
                </div>
            </div>
            
            <div class="card">
                <h2>📋 Bill of Materials</h2>
                <div id="bom-view">
                    <p style="color: #aaa;">No BOM available.</p>
                </div>
            </div>
        </div>
    </div>
    
    <script>
        // Tab switching
        document.querySelectorAll('.tab').forEach(tab => {
            tab.addEventListener('click', () => {
                document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
                document.querySelectorAll('.tab-content').forEach(c => c.classList.add('hidden'));
                tab.classList.add('active');
                document.getElementById(tab.dataset.tab).classList.remove('hidden');
            });
        });
        
        // Skill toggling
        document.querySelectorAll('.skill-item').forEach(item => {
            item.addEventListener('click', () => {
                item.classList.toggle('active');
            });
        });
        
        function toggleProvider(key) {
            fetch(`/api/provider/${key}/toggle`, { method: 'POST' })
                .then(r => r.json())
                .then(data => {
                    location.reload();
                });
        }
        
        function updateSettings(key) {
            const url = document.getElementById(key + '_url').value;
            const model = document.getElementById(key + '_model').value;
            const temp = parseFloat(document.getElementById(key + '_temp').value);
            const tokens = parseInt(document.getElementById(key + '_tokens').value);
            
            document.getElementById(key + '_temp_val').textContent = temp;
            document.getElementById(key + '_tokens_val').textContent = tokens;
            
            fetch(`/api/provider/${key}/settings`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ base_url: url, model: model || null, temperature: temp, max_tokens: tokens })
            });
        }
        
        function refreshModels(key) {
            fetch(`/api/provider/${key}/models`, { method: 'POST' })
                .then(r => r.json())
                .then(data => {
                    location.reload();
                });
        }
        
        function runWorkflow(step) {
            const machineType = document.getElementById('machine-type').value;
            const description = document.getElementById('app-description').value;
            const requirements = document.getElementById('requirements').value;
            
            const activeSkills = Array.from(document.querySelectorAll('.skill-item.active'))
                .map(el => el.dataset.skill);
            
            addLog('Starting workflow...', 'info');
            
            fetch('/api/workflow/run', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    step: step,
                    machine_type: machineType,
                    description: description,
                    requirements: requirements,
                    skills: activeSkills
                })
            })
            .then(r => r.json())
            .then(data => {
                if (data.success) {
                    addLog(data.message, 'success');
                    updateWorkflowStep(step, 'completed');
                    updateDesignSummary(data.design);
                } else {
                    addLog(data.error, 'error');
                    updateWorkflowStep(step, 'failed');
                }
            })
            .catch(err => {
                addLog('Error: ' + err, 'error');
            });
        }
        
        function addLog(message, type = 'info') {
            const log = document.getElementById('log-output');
            const entry = document.createElement('div');
            entry.className = `log-entry log-${type}`;
            entry.textContent = `[${new Date().toLocaleTimeString()}] ${message}`;
            log.appendChild(entry);
            log.scrollTop = log.scrollHeight;
        }
        
        function updateWorkflowStep(step, status) {
            const stepMap = {
                'define_application': 'step-define',
                'generate_concept': 'step-concept',
                'select_materials': 'step-materials',
                'plan_manufacturing': 'step-manufacturing',
                'simulate_production': 'step-simulation',
                'validate_design': 'step-validation'
            };
            
            const element = document.getElementById(stepMap[step]);
            if (element) {
                element.classList.remove('completed', 'active', 'failed');
                element.classList.add(status);
            }
        }
        
        function updateDesignSummary(design) {
            if (!design) return;
            
            document.getElementById('design-summary').innerHTML = `
                <div class="design-summary">
                    <div class="stat-row"><span class="stat-label">Name:</span><span class="stat-value">${design.name}</span></div>
                    <div class="stat-row"><span class="stat-label">Components:</span><span class="stat-value">${design.component_count}</span></div>
                    <div class="stat-row"><span class="stat-label">Assemblies:</span><span class="stat-value">${design.assembly_count}</span></div>
                    <div class="stat-row"><span class="stat-label">Total Mass:</span><span class="stat-value">${design.total_mass?.toFixed(3) || 'N/A'} kg</span></div>
                    <div class="stat-row"><span class="stat-label">Total Cost:</span><span class="stat-value">$${design.total_cost?.toFixed(2) || 'N/A'}</span></div>
                    <div class="stat-row"><span class="stat-label">Status:</span><span class="stat-value">${design.status}</span></div>
                </div>
            `;
        }
        
        // Poll for updates
        setInterval(() => {
            fetch('/api/status')
                .then(r => r.json())
                .then(data => {
                    // Update provider statuses
                });
        }, 5000);
    </script>
</body>
</html>
"""


@app.route('/')
def index():
    """Render the main GUI"""
    manager = get_llm_manager()
    status = manager.get_status()
    
    providers = []
    for key, info in status.items():
        providers.append({
            'key': key,
            'name': key.upper(),
            'status': 'active' if info['active'] else ('available' if info['available'] else 'unavailable'),
            'active': info['active'],
            'base_url': info['base_url'],
            'model': info['model'],
            'models': info['models'],
            'temperature': info['temperature'],
            'max_tokens': info['max_tokens']
        })
    
    return render_template_string(HTML_TEMPLATE, providers=providers)


@app.route('/api/status')
def api_status():
    """Get current system status"""
    manager = get_llm_manager()
    return jsonify(manager.get_status())


@app.route('/api/provider/<provider>/toggle', methods=['POST'])
def toggle_provider(provider):
    """Toggle a provider on/off"""
    manager = get_llm_manager()
    status = manager.get_status()
    
    if provider in status:
        current_enabled = status[provider]['enabled']
        manager.update_settings(provider, enabled=not current_enabled)
        if not current_enabled:
            manager.set_active(provider)
        return jsonify({'success': True, 'enabled': not current_enabled})
    
    return jsonify({'success': False, 'error': 'Provider not found'}), 404


@app.route('/api/provider/<provider>/settings', methods=['POST'])
def update_provider_settings(provider):
    """Update provider settings"""
    manager = get_llm_manager()
    data = request.json
    
    manager.update_settings(provider, **data)
    return jsonify({'success': True})


@app.route('/api/provider/<provider>/models', methods=['POST'])
def refresh_models(provider):
    """Refresh model list for a provider"""
    manager = get_llm_manager()
    
    if provider in manager.clients:
        client = manager.clients[provider]
        models = client.get_models()
        return jsonify({'success': True, 'models': models})
    
    return jsonify({'success': False, 'error': 'Provider not found'}), 404


@app.route('/api/workflow/run', methods=['POST'])
def run_workflow():
    """Run an agentic workflow step"""
    data = request.json
    step = data.get('step', 'define_application')
    machine_type = data.get('machine_type', 'drone_manufacturing')
    description = data.get('description', '')
    requirements = data.get('requirements', '')
    skills = data.get('skills', [])
    
    try:
        # Create or get builder
        builder_id = 'default'
        if builder_id not in builders:
            builders[builder_id] = MachineBuilder("Web Design")
        
        builder = builders[builder_id]
        
        # Initialize LLM if requested
        if 'use_llm' in data and data['use_llm']:
            builder.initialize_llm()
        
        result = {'success': False, 'message': '', 'design': None}
        
        if step == 'define_application':
            additional_reqs = []
            if requirements:
                for line in requirements.split('\n'):
                    if line.strip():
                        additional_reqs.append({
                            'category': 'performance',
                            'description': line.strip(),
                            'priority': 4
                        })
            
            builder.define_application(machine_type, {
                'description': description,
                'additional_requirements': additional_reqs
            })
            result = {'success': True, 'message': 'Application defined successfully'}
            
        elif step == 'generate_concept':
            builder.generate_concept()
            result = {'success': True, 'message': 'Concept generated'}
            
        elif step == 'select_materials':
            builder.select_materials({'minimize_weight': True, 'application': 'aerospace'})
            result = {'success': True, 'message': 'Materials selected'}
            
        elif step == 'plan_manufacturing':
            builder.plan_manufacturing()
            result = {'success': True, 'message': 'Manufacturing planned'}
            
        elif step == 'simulate_production':
            if builder.production_line:
                builder.simulate_production(hours=8)
                result = {'success': True, 'message': 'Simulation complete'}
            else:
                result = {'success': False, 'error': 'No production line configured'}
                
        elif step == 'validate_design':
            validation = builder.validate_design()
            result = {
                'success': validation.success,
                'message': validation.message,
                'data': validation.data
            }
        
        # Get design summary
        if result['success']:
            summary = builder.get_design_summary()
            result['design'] = {
                'name': summary.get('name', ''),
                'component_count': len(summary.get('components', [])),
                'assembly_count': len(summary.get('assemblies', [])),
                'total_mass': summary.get('total_mass'),
                'total_cost': summary.get('total_cost'),
                'status': summary.get('status', 'draft')
            }
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/design/export', methods=['GET'])
def export_design():
    """Export current design as JSON"""
    if 'default' in builders:
        builder = builders['default']
        return builder.export_design('json'), 200, {'Content-Type': 'application/json'}
    return jsonify({'error': 'No design available'}), 404


if __name__ == '__main__':
    print("🚀 Starting AutoMated Machine Builder GUI...")
    print("📡 Access at: http://localhost:5000")
    print("⚙️  Make sure LM Studio or Ollama is running for AI features")
    app.run(host='0.0.0.0', port=5000, debug=True)
