#!/usr/bin/env python3
"""
ARCHER Service Status Widget

Visual display for multi-service status (Claude, ChatGPT, Gemini).
Shows real-time service health, response times, and comparison results.

Features:
- Service health indicators (online/offline/error)
- Response time visualization
- Contradiction detection display
- Cost monitoring
- Rate limit warnings
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QProgressBar, QSizePolicy, QGridLayout
)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer
from PyQt6.QtGui import QColor, QFont, QPainter, QBrush
import time
from typing import Dict, Any, Optional


class ServiceStatusIndicator(QWidget):
    """Individual service status indicator."""
    
    def __init__(self, service_name: str):
        super().__init__()
        self.service_name = service_name
        self.status = "offline"  # online, offline, error, rate_limited
        self.latency = 0.0
        self.health_score = 100
        self.last_update = 0
        
        # Setup UI
        self._setup_ui()
        
    def _setup_ui(self):
        """Setup the service indicator UI."""
        layout = QVBoxLayout()
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(3)
        
        # Service name label
        self.name_label = QLabel(self.service_name.upper())
        self.name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.name_label.setStyleSheet("font-weight: bold; font-size: 14px;")
        
        # Status indicator (circle)
        self.status_indicator = QLabel()
        self.status_indicator.setFixedSize(20, 20)
        self.status_indicator.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._update_status_indicator()
        
        # Status label
        self.status_label = QLabel("OFFLINE")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setStyleSheet("font-size: 12px;")
        
        # Latency display
        self.latency_label = QLabel("-- ms")
        self.latency_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.latency_label.setStyleSheet("font-size: 11px; color: #666;")
        
        # Health bar
        self.health_bar = QProgressBar()
        self.health_bar.setRange(0, 100)
        self.health_bar.setValue(self.health_score)
        self.health_bar.setFixedHeight(8)
        self.health_bar.setTextVisible(False)
        
        # Add to layout
        status_layout = QHBoxLayout()
        status_layout.addWidget(self.status_indicator)
        status_layout.addWidget(self.status_label)
        status_layout.setContentsMargins(0, 0, 0, 0)
        
        layout.addWidget(self.name_label)
        layout.addLayout(status_layout)
        layout.addWidget(self.latency_label)
        layout.addWidget(self.health_bar)
        
        self.setLayout(layout)
        self.setFixedSize(120, 100)
        self.setStyleSheet("""
            QWidget {
                background-color: #222;
                border-radius: 8px;
                border: 1px solid #444;
            }
        """)
    
    def _update_status_indicator(self):
        """Update the status indicator color and text."""
        if self.status == "online":
            self.status_indicator.setStyleSheet("""
                QLabel {
                    background-color: #4CAF50;
                    border-radius: 10px;
                    border: 2px solid #2E7D32;
                }
            """)
            self.status_label.setText("ONLINE")
            self.status_label.setStyleSheet("color: #4CAF50;")
            
        elif self.status == "offline":
            self.status_indicator.setStyleSheet("""
                QLabel {
                    background-color: #666;
                    border-radius: 10px;
                    border: 2px solid #444;
                }
            """)
            self.status_label.setText("OFFLINE")
            self.status_label.setStyleSheet("color: #999;")
            
        elif self.status == "error":
            self.status_indicator.setStyleSheet("""
                QLabel {
                    background-color: #F44336;
                    border-radius: 10px;
                    border: 2px solid #C62828;
                }
            """)
            self.status_label.setText("ERROR")
            self.status_label.setStyleSheet("color: #F44336;")
            
        elif self.status == "rate_limited":
            self.status_indicator.setStyleSheet("""
                QLabel {
                    background-color: #FF9800;
                    border-radius: 10px;
                    border: 2px solid #E65100;
                }
            """)
            self.status_label.setText("RATE LIMIT")
            self.status_label.setStyleSheet("color: #FF9800;")
    
    def update_status(self, status: str, latency: float = 0.0, health_score: int = 100):
        """Update the service status."""
        self.status = status
        self.latency = latency
        self.health_score = health_score
        self.last_update = time.time()
        
        # Update UI
        self._update_status_indicator()
        self.latency_label.setText(f"{latency:.0f}ms" if latency > 0 else "-- ms")
        self.health_bar.setValue(health_score)
        
        # Update health bar color based on score
        if health_score > 70:
            self.health_bar.setStyleSheet("""
                QProgressBar {
                    border: 1px solid #333;
                    border-radius: 4px;
                    text-align: center;
                }
                QProgressBar::chunk {
                    background-color: #4CAF50;
                }
            """)
        elif health_score > 30:
            self.health_bar.setStyleSheet("""
                QProgressBar {
                    border: 1px solid #333;
                    border-radius: 4px;
                    text-align: center;
                }
                QProgressBar::chunk {
                    background-color: #FF9800;
                }
            """)
        else:
            self.health_bar.setStyleSheet("""
                QProgressBar {
                    border: 1px solid #333;
                    border-radius: 4px;
                    text-align: center;
                }
                QProgressBar::chunk {
                    background-color: #F44336;
                }
            """)


class ComparisonVisualization(QWidget):
    """Response comparison visualization widget."""
    
    def __init__(self):
        super().__init__()
        self.has_contradictions = False
        self.similarity_score = 0.0
        self.services_compared = []
        
        # Setup UI
        self._setup_ui()
        
    def _setup_ui(self):
        """Setup the comparison visualization UI."""
        layout = QVBoxLayout()
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(8)
        
        # Title
        title_label = QLabel("Response Comparison")
        title_label.setStyleSheet("font-weight: bold; font-size: 16px; color: #EEE;")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Similarity meter
        self.similarity_label = QLabel("Similarity: --%")
        self.similarity_label.setStyleSheet("font-size: 14px; color: #4CAF50;")
        self.similarity_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Similarity bar
        self.similarity_bar = QProgressBar()
        self.similarity_bar.setRange(0, 100)
        self.similarity_bar.setValue(0)
        self.similarity_bar.setFixedHeight(12)
        self.similarity_bar.setTextVisible(False)
        self.similarity_bar.setStyleSheet("""
            QProgressBar {
                border: 1px solid #333;
                border-radius: 6px;
                background-color: #333;
            }
            QProgressBar::chunk {
                background-color: #4CAF50;
            }
        """)
        
        # Contradiction indicator
        self.contradiction_indicator = QLabel()
        self.contradiction_indicator.setFixedSize(24, 24)
        self.contradiction_indicator.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._update_contradiction_indicator()
        
        # Services compared
        self.services_label = QLabel("Services: None")
        self.services_label.setStyleSheet("font-size: 12px; color: #999;")
        self.services_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Add to layout
        layout.addWidget(title_label)
        layout.addWidget(self.similarity_label)
        layout.addWidget(self.similarity_bar)
        
        # Contradiction layout
        contradiction_layout = QHBoxLayout()
        contradiction_layout.addStretch()
        contradiction_layout.addWidget(self.contradiction_indicator)
        contradiction_layout.addStretch()
        layout.addLayout(contradiction_layout)
        
        layout.addWidget(self.services_label)
        
        self.setLayout(layout)
        self.setFixedHeight(150)
        self.setStyleSheet("""
            QWidget {
                background-color: #1E1E1E;
                border-radius: 8px;
                border: 1px solid #444;
            }
        """)
    
    def _update_contradiction_indicator(self):
        """Update the contradiction indicator."""
        if self.has_contradictions:
            self.contradiction_indicator.setStyleSheet("""
                QLabel {
                    background-color: #F44336;
                    border-radius: 12px;
                    border: 2px solid #C62828;
                }
            """)
            self.contradiction_indicator.setToolTip("Contradictions detected!")
        else:
            self.contradiction_indicator.setStyleSheet("""
                QLabel {
                    background-color: #4CAF50;
                    border-radius: 12px;
                    border: 2px solid #2E7D32;
                }
            """)
            self.contradiction_indicator.setToolTip("No contradictions")
    
    def update_comparison(self, has_contradictions: bool, similarity_score: float, services: List[str]):
        """Update the comparison visualization."""
        self.has_contradictions = has_contradictions
        self.similarity_score = similarity_score
        self.services_compared = services
        
        # Update UI
        self.similarity_label.setText(f"Similarity: {similarity_score:.1f}%")
        self.similarity_bar.setValue(int(similarity_score))
        
        # Update similarity bar color
        if similarity_score > 70:
            self.similarity_bar.setStyleSheet("""
                QProgressBar {
                    border: 1px solid #333;
                    border-radius: 6px;
                    background-color: #333;
                }
                QProgressBar::chunk {
                    background-color: #4CAF50;
                }
            """)
        elif similarity_score > 40:
            self.similarity_bar.setStyleSheet("""
                QProgressBar {
                    border: 1px solid #333;
                    border-radius: 6px;
                    background-color: #333;
                }
                QProgressBar::chunk {
                    background-color: #FF9800;
                }
            """)
        else:
            self.similarity_bar.setStyleSheet("""
                QProgressBar {
                    border: 1px solid #333;
                    border-radius: 6px;
                    background-color: #333;
                }
                QProgressBar::chunk {
                    background-color: #F44336;
                }
            """)
        
        self._update_contradiction_indicator()
        self.services_label.setText(f"Services: {', '.join(services)}")


class CostMonitor(QWidget):
    """Service cost monitoring widget."""
    
    def __init__(self):
        super().__init__()
        self.total_cost = 0.0
        self.session_cost = 0.0
        self.cost_limit = 10.0  # $10 default limit
        
        # Setup UI
        self._setup_ui()
        
        # Timer for cost monitoring
        self.timer = QTimer()
        self.timer.setInterval(1000)
        self.timer.timeout.connect(self._check_cost_limit)
        self.timer.start()
        
    def _setup_ui(self):
        """Setup the cost monitor UI."""
        layout = QVBoxLayout()
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(6)
        
        # Title
        title_label = QLabel("Cost Monitor")
        title_label.setStyleSheet("font-weight: bold; font-size: 14px; color: #EEE;")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Session cost
        self.session_label = QLabel("Session: $0.00")
        self.session_label.setStyleSheet("font-size: 16px; color: #4CAF50;")
        self.session_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Total cost
        self.total_label = QLabel("Total: $0.00")
        self.total_label.setStyleSheet("font-size: 12px; color: #999;")
        self.total_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Cost limit
        self.limit_label = QLabel("Limit: $10.00")
        self.limit_label.setStyleSheet("font-size: 11px; color: #666;")
        self.limit_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Cost progress bar
        self.cost_bar = QProgressBar()
        self.cost_bar.setRange(0, 100)
        self.cost_bar.setValue(0)
        self.cost_bar.setFixedHeight(8)
        self.cost_bar.setTextVisible(False)
        self.cost_bar.setStyleSheet("""
            QProgressBar {
                border: 1px solid #333;
                border-radius: 4px;
                background-color: #333;
            }
            QProgressBar::chunk {
                background-color: #4CAF50;
            }
        """)
        
        # Add to layout
        layout.addWidget(title_label)
        layout.addWidget(self.session_label)
        layout.addWidget(self.total_label)
        layout.addWidget(self.limit_label)
        layout.addWidget(self.cost_bar)
        
        self.setLayout(layout)
        self.setFixedHeight(120)
        self.setStyleSheet("""
            QWidget {
                background-color: #1E1E1E;
                border-radius: 8px;
                border: 1px solid #444;
            }
        """)
        
    def _check_cost_limit(self):
        """Check if cost limit is being approached."""
        percentage = (self.session_cost / self.cost_limit) * 100
        self.cost_bar.setValue(int(percentage))
        
        # Change color based on usage
        if percentage > 90:
            self.cost_bar.setStyleSheet("""
                QProgressBar {
                    border: 1px solid #333;
                    border-radius: 4px;
                    background-color: #333;
                }
                QProgressBar::chunk {
                    background-color: #F44336;
                }
            """)
            self.session_label.setStyleSheet("font-size: 16px; color: #F44336;")
        elif percentage > 70:
            self.cost_bar.setStyleSheet("""
                QProgressBar {
                    border: 1px solid #333;
                    border-radius: 4px;
                    background-color: #333;
                }
                QProgressBar::chunk {
                    background-color: #FF9800;
                }
            """)
            self.session_label.setStyleSheet("font-size: 16px; color: #FF9800;")
        else:
            self.cost_bar.setStyleSheet("""
                QProgressBar {
                    border: 1px solid #333;
                    border-radius: 4px;
                    background-color: #333;
                }
                QProgressBar::chunk {
                    background-color: #4CAF50;
                }
            """)
            self.session_label.setStyleSheet("font-size: 16px; color: #4CAF50;")
    
    def update_cost(self, service_cost: float, total_cost: float):
        """Update the cost display."""
        self.session_cost = service_cost
        self.total_cost = total_cost
        
        self.session_label.setText(f"Session: ${service_cost:.4f}")
        self.total_label.setText(f"Total: ${total_cost:.4f}")
        
        # Update progress bar
        if self.cost_limit > 0:
            percentage = (service_cost / self.cost_limit) * 100
            self.cost_bar.setValue(int(percentage))
    
    def set_cost_limit(self, limit: float):
        """Set the cost limit."""
        self.cost_limit = limit
        self.limit_label.setText(f"Limit: ${limit:.2f}")


class ServiceStatusWidget(QWidget):
    """Main service status widget containing all components."""
    
    def __init__(self):
        super().__init__()
        self._setup_ui()
        
        # Connect to event integration
        from gui.event_integration import EventManager
        self.event_manager = EventManager
        self._connect_events()
        
    def _setup_ui(self):
        """Setup the main service status widget UI."""
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(10)
        
        # Title
        title_layout = QHBoxLayout()
        title_label = QLabel("Service Status Dashboard")
        title_label.setStyleSheet("""
            font-weight: bold;
            font-size: 18px;
            color: #EEE;
            margin-bottom: 5px;
        """)
        title_layout.addWidget(title_label)
        title_layout.addStretch()
        
        # Services grid
        services_layout = QGridLayout()
        services_layout.setContentsMargins(0, 0, 0, 0)
        services_layout.setSpacing(10)
        services_layout.setHorizontalSpacing(15)
        
        # Create service indicators
        self.claude_indicator = ServiceStatusIndicator("Claude")
        self.chatgpt_indicator = ServiceStatusIndicator("ChatGPT")
        self.gemini_indicator = ServiceStatusIndicator("Gemini")
        
        services_layout.addWidget(self.claude_indicator, 0, 0)
        services_layout.addWidget(self.chatgpt_indicator, 0, 1)
        services_layout.addWidget(self.gemini_indicator, 0, 2)
        
        # Comparison visualization
        self.comparison_widget = ComparisonVisualization()
        
        # Cost monitor
        self.cost_monitor = CostMonitor()
        
        # Add to main layout
        main_layout.addLayout(title_layout)
        main_layout.addLayout(services_layout)
        main_layout.addWidget(self.comparison_widget)
        main_layout.addWidget(self.cost_monitor)
        main_layout.addStretch()
        
        self.setLayout(main_layout)
        self.setStyleSheet("""
            QWidget {
                background-color: #121212;
                border-radius: 10px;
                padding: 10px;
            }
        """)
        
        # Set minimum size
        self.setMinimumWidth(400)
        self.setMinimumHeight(500)
        
    def _connect_events(self):
        """Connect to event signals from event integration."""
        event_integration = self.event_manager.get_event_integration()
        
        # Connect service status updates
        event_integration.service_status_updated.connect(self._handle_service_status)
        
        # Connect comparison results
        event_integration.comparison_result.connect(self._handle_comparison_result)
        
        # Connect cost updates
        event_integration.service_status_updated.connect(self._handle_cost_update)
        
    def _handle_service_status(self, data: Dict[str, Any]):
        """Handle service status update events."""
        status = data.get('status', '')
        
        if status == 'query_started':
            # Query started - update all services to "thinking" state
            services = data.get('services', [])
            for service in services:
                self._update_service_status(service, 'online', health_score=95)
                
        elif status == 'first_response':
            # First response received
            service = data.get('service', '')
            latency = data.get('latency', 0)
            
            if service.lower() == 'claude':
                self.claude_indicator.update_status('online', latency, 98)
            elif service.lower() == 'chatgpt':
                self.chatgpt_indicator.update_status('online', latency, 98)
            elif service.lower() == 'gemini':
                self.gemini_indicator.update_status('online', latency, 98)
                
        elif status == 'all_responses':
            # All responses received
            services_succeeded = data.get('services_succeeded', 0)
            services_queried = data.get('services_queried', 0)
            
            # Update health based on success rate
            success_rate = services_succeeded / services_queried if services_queried > 0 else 0
            health_score = int(70 + success_rate * 30)  # 70-100 range
            
            # Update all services
            if services_queried >= 1:
                self.claude_indicator.update_status('online', health_score=health_score)
            if services_queried >= 2:
                self.chatgpt_indicator.update_status('online', health_score=health_score)
            if services_queried >= 3:
                self.gemini_indicator.update_status('online', health_score=health_score)
                
        elif status == 'error':
            # Service error
            service = data.get('service', '')
            
            if service.lower() == 'claude':
                self.claude_indicator.update_status('error', health_score=30)
            elif service.lower() == 'chatgpt':
                self.chatgpt_indicator.update_status('error', health_score=30)
            elif service.lower() == 'gemini':
                self.gemini_indicator.update_status('error', health_score=30)
                
        elif status == 'health_update':
            # Health update
            service = data.get('service', '')
            health_status = data.get('health_status', '')
            
            # Map health status to our system
            if health_status == 'healthy':
                status = 'online'
                health_score = 100
            elif health_status == 'degraded':
                status = 'online'
                health_score = 60
            elif health_status == 'unhealthy':
                status = 'error'
                health_score = 20
            else:
                status = 'offline'
                health_score = 0
                
            self._update_service_status(service, status, health_score)
            
        elif status == 'rate_limit':
            # Rate limit
            service = data.get('service', '')
            self._update_service_status(service, 'rate_limited', health_score=40)
    
    def _update_service_status(self, service_name: str, status: str, health_score: int = 100):
        """Update a specific service status."""
        service_name = service_name.lower()
        
        if service_name == 'claude':
            self.claude_indicator.update_status(status, health_score=health_score)
        elif service_name == 'chatgpt':
            self.chatgpt_indicator.update_status(status, health_score=health_score)
        elif service_name == 'gemini':
            self.gemini_indicator.update_status(status, health_score=health_score)
    
    def _handle_comparison_result(self, data: Dict[str, Any]):
        """Handle comparison result events."""
        has_contradictions = data.get('has_contradictions', False)
        similarity_score = data.get('similarity_score', 0.0)
        
        # Determine which services were compared
        services = []
        if self.claude_indicator.status == 'online':
            services.append('Claude')
        if self.chatgpt_indicator.status == 'online':
            services.append('ChatGPT')
        if self.gemini_indicator.status == 'online':
            services.append('Gemini')
        
        self.comparison_widget.update_comparison(
            has_contradictions, 
            similarity_score, 
            services
        )
    
    def _handle_cost_update(self, data: Dict[str, Any]):
        """Handle cost update events."""
        status = data.get('status', '')
        
        if status == 'cost_update':
            service = data.get('service', '')
            cost = data.get('cost', 0.0)
            total_cost = data.get('total_cost', 0.0)
            
            # Update cost monitor
            self.cost_monitor.update_cost(cost, total_cost)
    
    def reset_all_services(self):
        """Reset all service indicators to offline state."""
        self.claude_indicator.update_status('offline', health_score=0)
        self.chatgpt_indicator.update_status('offline', health_score=0)
        self.gemini_indicator.update_status('offline', health_score=0)
        
        # Reset comparison
        self.comparison_widget.update_comparison(False, 0.0, [])
        
        # Reset cost monitor
        self.cost_monitor.update_cost(0.0, 0.0)


# Test the widget
if __name__ == "__main__":
    import sys
    from PyQt6.QtWidgets import QApplication
    
    app = QApplication(sys.argv)
    
    # Create and show the widget
    widget = ServiceStatusWidget()
    widget.show()
    
    # Test updates
    widget.claude_indicator.update_status('online', 120, 95)
    widget.chatgpt_indicator.update_status('online', 80, 88)
    widget.gemini_indicator.update_status('rate_limited', 0, 40)
    
    widget.comparison_widget.update_comparison(True, 65.5, ['Claude', 'ChatGPT'])
    widget.cost_monitor.update_cost(1.25, 4.75)
    
    sys.exit(app.exec())