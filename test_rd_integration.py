#!/usr/bin/env python3
"""Test script for R&D Integration Pipeline."""

import sys
import os
sys.path.append('backend')

from rd_integration import RDIIntegration

def test_rd_pipeline():
    """Test the complete R&D integration pipeline."""
    
    print("=== Testing R&D Integration Pipeline ===\n")
    
    # Initialize R&D integration
    rd_manager = RDIIntegration()
    
    # Step 1: Create a discovery report
    print("1. Creating discovery report...")
    discovery_data = {
        'discovery_name': 'Advanced Text Processing Model',
        'discovery_type': 'AI Model',
        'description': 'A new state-of-the-art text processing model that offers 30% better performance than current models with similar VRAM requirements.',
        'source': 'arXiv research paper and GitHub repository',
        'potential_benefits': [
            '30% faster text processing',
            '20% lower memory usage',
            'Better accuracy on complex tasks',
            'Supports multi-language processing'
        ],
        'compatibility_analysis': 'Should be compatible with current PyTorch setup. Requires transformers library version 4.30+.',
        'performance_metrics': {
            'processing_speed': '+30%',
            'accuracy': '+15%',
            'memory_usage': '-20%'
        },
        'vram_requirements': '8GB minimum, 16GB recommended (similar to current models)',
        'implementation_complexity': 'Medium',
        'discovered_by': 'R&D Agent v2.1'
    }
    
    success = rd_manager.create_discovery_report(discovery_data)
    print(f"   Discovery report created: {success}\n")
    
    # Find the created discovery file
    discovery_files = [f for f in os.listdir('reports/discoveries') if f.endswith('_discovery.md')]
    if discovery_files:
        discovery_file = os.path.join('reports/discoveries', discovery_files[0])
        print(f"   Discovery file: {discovery_file}\n")
        
        # Step 2: Evaluate the discovery
        print("2. Evaluating discovery...")
        evaluation = rd_manager.evaluate_discovery(discovery_file)
        print(f"   Integration recommended: {evaluation['integration_recommended']}")
        print(f"   Estimated effort: {evaluation['estimated_effort']}")
        print(f"   Risk assessment: {evaluation['risk_assessment']}")
        print(f"   Evaluation notes:")
        for note in evaluation['evaluation_notes']:
            print(f"     - {note}")
        print()
        
        # Step 3: Create integration plan
        print("3. Creating integration plan...")
        plan_success = rd_manager.create_integration_plan(discovery_file, evaluation)
        print(f"   Integration plan created: {plan_success}\n")
        
        # Find the created integration plan
        plan_files = [f for f in os.listdir('reports/integration_plans') if f.endswith('_integration_plan.md')]
        if plan_files:
            plan_file = os.path.join('reports/integration_plans', plan_files[0])
            print(f"   Integration plan file: {plan_file}\n")
            
            # Step 4: Test the integration
            print("4. Testing integration...")
            test_results = rd_manager.test_integration(plan_file, 'isolated')
            print(f"   Test environment: {test_results['test_environment']}")
            print(f"   Tests passed: {test_results['tests_passed']}")
            print(f"   Tests failed: {test_results['tests_failed']}")
            print(f"   Performance impact: {test_results['performance_impact']}")
            print(f"   Overall status: {test_results['overall_status']}")
            print(f"   Recommendations:")
            for rec in test_results['recommendations']:
                print(f"     - {rec}")
            print()
            
            # Step 5: Request user approval
            print("5. Requesting user approval...")
            approval_success = rd_manager.request_user_approval(
                plan_file, 
                "New text processing model ready for deployment. Testing shows 30% performance improvement."
            )
            print(f"   Approval requested: {approval_success}\n")
            
            # Find approval request
            approval_files = [f for f in os.listdir('reports/approvals') if f.endswith('_approval_request.json')]
            if approval_files:
                approval_file = os.path.join('reports/approvals', approval_files[0])
                print(f"   Approval request file: {approval_file}\n")
                
                # Step 6: Deploy integration (simulated)
                print("6. Deploying integration...")
                deployment_results = rd_manager.deploy_integration(plan_file, approval_file)
                print(f"   Deployment status: {deployment_results['deployment_status']}")
                print(f"   Components deployed: {len(deployment_results['components_deployed'])}")
                print(f"   Files modified: {len(deployment_results['files_modified'])}")
                print(f"   Warnings: {len(deployment_results['warnings'])}")
                print(f"   Errors: {len(deployment_results['errors'])}")
                print()
    
    print("=== R&D Integration Pipeline Test Complete ===")

if __name__ == '__main__':
    test_rd_pipeline()