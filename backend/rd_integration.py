"""R&D Integration Pipeline for ARCHER System.

This module handles the integration of new discoveries, innovations, and research
findings into the ARCHER system. It follows the process outlined in the
development plan:

1. R&D agent discovers new model/framework/technique
2. R&D agent creates discovery report in reports/discoveries/
3. Builder evaluates compatibility, performance, VRAM requirements
4. If beneficial, create integration plan
5. Test in isolated environment
6. Request user approval
7. Deploy if approved
"""

import os
import json
import logging
from typing import Dict, Any, Optional, List
from datetime import datetime
import subprocess
import sys

# Configure logging
logger = logging.getLogger(__name__)

class RDIIntegration:
    """R&D Integration Pipeline Manager."""
    
    def __init__(self):
        """Initialize R&D integration manager."""
        self.discovery_dir = "reports/discoveries"
        self.integration_plans_dir = "reports/integration_plans"
        
        # Ensure directories exist
        os.makedirs(self.discovery_dir, exist_ok=True)
        os.makedirs(self.integration_plans_dir, exist_ok=True)
    
    def create_discovery_report(self, discovery_data: Dict[str, Any]) -> bool:
        """Create a discovery report from R&D findings.
        
        Args:
            discovery_data: Dictionary containing discovery information including:
                - discovery_name: Name of the discovery
                - discovery_type: Type (model, framework, technique, etc.)
                - description: Detailed description
                - source: Where it was discovered
                - potential_benefits: Expected improvements
                - compatibility_analysis: Initial compatibility assessment
                - performance_metrics: Performance data if available
                - vram_requirements: VRAM requirements
                - implementation_complexity: Low/Medium/High
                - discovered_by: R&D agent name
                - discovery_date: Date of discovery
                
        Returns:
            True if report created successfully, False otherwise
        """
        try:
            # Validate required fields
            required_fields = ['discovery_name', 'discovery_type', 'description']
            for field in required_fields:
                if field not in discovery_data:
                    logger.error(f"Missing required field: {field}")
                    return False
            
            # Set default values
            discovery_data.setdefault('discovery_date', datetime.now().strftime('%Y-%m-%d'))
            discovery_data.setdefault('discovered_by', 'R&D Agent')
            
            # Create filename
            safe_name = discovery_data['discovery_name'].replace(' ', '_').replace('/', '_')
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"{timestamp}_{safe_name}_discovery.md"
            filepath = os.path.join(self.discovery_dir, filename)
            
            # Generate markdown report
            report_content = self._generate_discovery_report_markdown(discovery_data)
            
            # Write report
            with open(filepath, 'w') as f:
                f.write(report_content)
            
            logger.info(f"Created discovery report: {filename}")
            return True
            
        except Exception as e:
            logger.error(f"Error creating discovery report: {e}")
            return False
    
    def _generate_discovery_report_markdown(self, data: Dict[str, Any]) -> str:
        """Generate markdown content for discovery report."""
        
        report = f"# R&D Discovery Report: {data['discovery_name']}\n\n"
        report += f"**Discovery Date:** {data['discovery_date']}\n\n"
        report += f"**Discovered By:** {data['discovered_by']}\n\n"
        report += f"**Discovery Type:** {data['discovery_type']}\n\n"
        
        report += "## Description\n\n"
        report += f"{data['description']}\n\n"
        
        if 'source' in data:
            report += f"**Source:** {data['source']}\n\n"
        
        report += "## Analysis\n\n"
        
        if 'potential_benefits' in data:
            report += "### Potential Benefits\n\n"
            if isinstance(data['potential_benefits'], list):
                for benefit in data['potential_benefits']:
                    report += f"- {benefit}\n"
            else:
                report += f"{data['potential_benefits']}\n"
            report += "\n"
        
        if 'compatibility_analysis' in data:
            report += "### Compatibility Analysis\n\n"
            report += f"{data['compatibility_analysis']}\n\n"
        
        if 'performance_metrics' in data:
            report += "### Performance Metrics\n\n"
            report += f"```\n{json.dumps(data['performance_metrics'], indent=2)}\n```\n\n"
        
        if 'vram_requirements' in data:
            report += f"### VRAM Requirements\n\n{data['vram_requirements']}\n\n"
        
        if 'implementation_complexity' in data:
            report += f"### Implementation Complexity\n\n{data['implementation_complexity']}\n\n"
        
        report += "## Recommendations\n\n"
        report += "This discovery should be evaluated by the Builder Agent for potential integration.\n\n"
        
        report += "## Next Steps\n\n"
        report += "1. Builder Agent to evaluate compatibility and benefits\n"
        report += "2. Create integration plan if beneficial\n"
        report += "3. Test in isolated environment\n"
        report += "4. Request user approval for deployment\n"
        
        return report
    
    def evaluate_discovery(self, discovery_file: str) -> Dict[str, Any]:
        """Evaluate a discovery for integration potential.
        
        Args:
            discovery_file: Path to discovery report file
            
        Returns:
            Dictionary with evaluation results including:
            - integration_recommended: Boolean
            - evaluation_notes: Detailed analysis
            - estimated_effort: Development effort estimate
            - risk_assessment: Risk level
            - recommended_next_steps: Action items
        """
        try:
            # Read discovery report
            with open(discovery_file, 'r') as f:
                content = f.read()
            
            # Parse basic information (simple parsing for demo)
            # In a real implementation, this would be more sophisticated
            
            evaluation = {
                'integration_recommended': True,  # Default to True for demo
                'evaluation_notes': [],
                'estimated_effort': 'Medium',
                'risk_assessment': 'Low',
                'recommended_next_steps': []
            }
            
            # Basic analysis based on content
            if 'VRAM' in content or 'vram' in content:
                evaluation['evaluation_notes'].append("VRAM requirements mentioned - need to verify compatibility with current system")
            
            if 'performance' in content.lower():
                evaluation['evaluation_notes'].append("Performance improvements mentioned - could be beneficial")
            
            if 'complexity' in content.lower() and 'high' in content.lower():
                evaluation['estimated_effort'] = 'High'
                evaluation['risk_assessment'] = 'Medium'
            
            evaluation['recommended_next_steps'] = [
                "Create detailed integration plan",
                "Set up isolated testing environment",
                "Develop prototype implementation",
                "Request user approval for integration"
            ]
            
            return evaluation
            
        except Exception as e:
            logger.error(f"Error evaluating discovery: {e}")
            return {
                'integration_recommended': False,
                'evaluation_notes': [f"Evaluation failed: {e}"],
                'estimated_effort': 'Unknown',
                'risk_assessment': 'High',
                'recommended_next_steps': ['Fix evaluation errors and retry']
            }
    
    def create_integration_plan(self, discovery_file: str, evaluation_results: Dict[str, Any]) -> bool:
        """Create an integration plan for a discovery.
        
        Args:
            discovery_file: Path to discovery report
            evaluation_results: Results from evaluation
            
        Returns:
            True if plan created successfully, False otherwise
        """
        try:
            # Extract discovery name from filename
            basename = os.path.basename(discovery_file)
            if '_discovery.md' in basename:
                discovery_name = basename.split('_discovery.md')[0]
                # Remove timestamp if present (format: YYYYMMDD_HHMMSS_)
                parts = discovery_name.split('_')
                if len(parts) > 1 and len(parts[0]) == 15 and parts[0].isdigit():
                    # Remove timestamp (first part if it's 15 digits)
                    discovery_name = '_'.join(parts[1:])
            else:
                discovery_name = basename.replace('.md', '')
            
            # Create integration plan
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            plan_filename = f"{timestamp}_{discovery_name}_integration_plan.md"
            plan_filepath = os.path.join(self.integration_plans_dir, plan_filename)
            
            plan_content = self._generate_integration_plan_content(
                discovery_file, evaluation_results
            )
            
            with open(plan_filepath, 'w') as f:
                f.write(plan_content)
            
            logger.info(f"Created integration plan: {plan_filename}")
            return True
            
        except Exception as e:
            logger.error(f"Error creating integration plan: {e}")
            return False
    
    def _generate_integration_plan_content(self, discovery_file: str, evaluation: Dict[str, Any]) -> str:
        """Generate integration plan content."""
        
        # Extract discovery name from filename more robustly
        basename = os.path.basename(discovery_file)
        if '_discovery.md' in basename:
            discovery_name = basename.split('_discovery.md')[0]
            # Remove timestamp if present (format: YYYYMMDD_HHMMSS_)
            parts = discovery_name.split('_')
            if len(parts) > 1 and len(parts[0]) == 15 and parts[0].isdigit():
                # Remove timestamp (first part if it's 15 digits)
                discovery_name = '_'.join(parts[1:])
        else:
            discovery_name = basename.replace('.md', '')
        
        plan = f"# Integration Plan: {discovery_name}\n\n"
        plan += f"**Plan Created:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        plan += f"**Status:** Draft\n\n"
        plan += f"**Integration Recommended:** {evaluation['integration_recommended']}\n\n"
        
        plan += "## Evaluation Summary\n\n"
        plan += f"- **Estimated Effort:** {evaluation['estimated_effort']}\n"
        plan += f"- **Risk Assessment:** {evaluation['risk_assessment']}\n\n"
        
        plan += "### Evaluation Notes\n\n"
        for note in evaluation['evaluation_notes']:
            plan += f"- {note}\n"
        plan += "\n"
        
        plan += "## Integration Strategy\n\n"
        plan += "### Phase 1: Preparation\n\n"
        plan += "- [ ] Review discovery report in detail\n"
        plan += "- [ ] Set up isolated testing environment\n"
        plan += "- [ ] Identify required dependencies\n"
        plan += "- [ ] Create backup of current system\n\n"
        
        plan += "### Phase 2: Implementation\n\n"
        plan += "- [ ] Develop prototype implementation\n"
        plan += "- [ ] Test in isolated environment\n"
        plan += "- [ ] Measure performance impact\n"
        plan += "- [ ] Verify VRAM/RAM requirements\n"
        plan += "- [ ] Update documentation\n\n"
        
        plan += "### Phase 3: Deployment\n\n"
        plan += "- [ ] Request user approval\n"
        plan += "- [ ] Create system backup\n"
        plan += "- [ ] Deploy to production\n"
        plan += "- [ ] Monitor performance\n"
        plan += "- [ ] Rollback if issues arise\n\n"
        
        plan += "## Next Steps\n\n"
        for i, step in enumerate(evaluation['recommended_next_steps'], 1):
            plan += f"{i}. {step}\n"
        
        plan += "\n## Approval\n\n"
        plan += "**Approval Status:** Pending\n"
        plan += "**Approved By:** \n"
        plan += "**Approval Date:** \n"
        
        return plan
    
    def test_integration(self, integration_plan: str, test_environment: str = "isolated") -> Dict[str, Any]:
        """Test an integration in a specified environment.
        
        Args:
            integration_plan: Path to integration plan
            test_environment: Environment to test in ('isolated', 'staging', 'production')
            
        Returns:
            Dictionary with test results
        """
        # In a real implementation, this would actually run tests
        # For this demo, we'll simulate the process
        
        test_results = {
            'test_environment': test_environment,
            'start_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'end_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'tests_passed': 0,
            'tests_failed': 0,
            'performance_impact': 'None detected',
            'vram_usage': 'Within limits',
            'compatibility_issues': [],
            'overall_status': 'Success',
            'recommendations': []
        }
        
        # Simulate some test results
        if test_environment == "isolated":
            test_results.update({
                'tests_passed': 8,
                'tests_failed': 2,
                'performance_impact': '+15% processing speed',
                'recommendations': [
                    'Fix the 2 failed tests',
                    'Optimize memory usage',
                    'Ready for staging environment testing'
                ]
            })
        
        return test_results
    
    def request_user_approval(self, integration_plan: str, approval_message: str = "") -> bool:
        """Request user approval for integration deployment.
        
        Args:
            integration_plan: Path to integration plan
            approval_message: Custom message for approval request
            
        Returns:
            True if approval requested successfully, False otherwise
        """
        # In a real system, this would send a notification to the user
        # For this demo, we'll just log it and create an approval request file
        
        try:
            plan_name = os.path.basename(integration_plan)
            
            approval_request = {
                'integration_plan': plan_name,
                'request_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'status': 'Pending',
                'message': approval_message or 'Integration ready for deployment. Approval requested.',
                'requested_by': 'Builder Agent'
            }
            
            # Create approval request file
            approval_dir = "reports/approvals"
            os.makedirs(approval_dir, exist_ok=True)
            
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            approval_filename = f"{timestamp}_{plan_name}_approval_request.json"
            approval_filepath = os.path.join(approval_dir, approval_filename)
            
            with open(approval_filepath, 'w') as f:
                json.dump(approval_request, f, indent=2)
            
            logger.info(f"Created approval request: {approval_filename}")
            return True
            
        except Exception as e:
            logger.error(f"Error creating approval request: {e}")
            return False
    
    def deploy_integration(self, integration_plan: str, approval_file: str) -> Dict[str, Any]:
        """Deploy an approved integration.
        
        Args:
            integration_plan: Path to integration plan
            approval_file: Path to approval file
            
        Returns:
            Dictionary with deployment results
        """
        # In a real system, this would actually deploy the integration
        # For this demo, we'll simulate the process
        
        deployment_results = {
            'deployment_status': 'Success',
            'start_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'end_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'components_deployed': [],
            'files_modified': [],
            'dependencies_added': [],
            'warnings': [],
            'errors': []
        }
        
        # Simulate deployment
        plan_name = os.path.basename(integration_plan)
        deployment_results['components_deployed'].append(plan_name)
        deployment_results['files_modified'].append('backend/tools/__init__.py')
        deployment_results['warnings'].append('System restart recommended after deployment')
        
        logger.info(f"Deployed integration: {plan_name}")
        
        return deployment_results