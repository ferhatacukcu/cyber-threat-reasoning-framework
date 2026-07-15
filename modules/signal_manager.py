# modules/signal_manager.py - Hybrid Signal Manager
import os
import sys
import importlib
import inspect
from typing import List, Dict, Any
from modules.signal_plugin import SignalPlugin, Signal
from modules.signals.data_driven import DataDrivenPluginFactory

class SignalManager:
    def __init__(self, data_dir: str = "data", load_static: bool = False):
        self.data_dir = data_dir
        self.load_static = load_static
        self.plugins: Dict[str, SignalPlugin] = {}
        self.load_plugins()
    
    def load_plugins(self):
        """Tüm plugin'leri yükle: Data-driven + Static (opsiyonel)"""
        self.plugins = {}
        
        # 1. Data-driven plugin'ler (signal_library.json'dan)
        print(f"  [DATA] signal_library.json'dan plugin'ler yükleniyor...")
        factory = DataDrivenPluginFactory(self.data_dir)
        data_plugins = factory.create_plugins()
        
        for plugin in data_plugins:
            self.plugins[plugin.id] = plugin
            print(f"  [PLUGIN] Loaded: {plugin.id} (data-driven, weight: {plugin.weight})")
        
        # 2. Static plugin'ler (opsiyonel - sadece data-driven'da olmayanlar)
        if self.load_static:
            signals_dir = os.path.join(os.path.dirname(__file__), 'signals')
            if os.path.exists(signals_dir):
                for root, dirs, files in os.walk(signals_dir):
                    for file in files:
                        if file.endswith('.py') and not file.startswith('__') and file != 'data_driven.py':
                            module_path = os.path.join(root, file)
                            module_name = os.path.splitext(file)[0]
                            rel_path = os.path.relpath(root, os.path.dirname(__file__))
                            import_path = f"modules.{rel_path.replace(os.sep, '.')}.{module_name}"
                            
                            try:
                                module = importlib.import_module(import_path)
                                for name, obj in inspect.getmembers(module):
                                    if (inspect.isclass(obj) and 
                                        issubclass(obj, SignalPlugin) and 
                                        obj != SignalPlugin and
                                        obj.__module__ == module.__name__):
                                        plugin = obj(self.data_dir)
                                        if plugin.id not in self.plugins:
                                            self.plugins[plugin.id] = plugin
                                            print(f"  [PLUGIN] Loaded: {plugin.id} (static)")
                            except Exception as e:
                                print(f"  [ERROR] Failed to load {import_path}: {e}")
    
    def extract_all(self, text: str) -> List[Signal]:
        """Tüm plugin'leri çalıştır"""
        signals = []
        for plugin in self.plugins.values():
            try:
                signal = plugin.build_signal(text)
                if signal:
                    signals.append(signal)
            except Exception as e:
                print(f"  [ERROR] Plugin {plugin.id} failed: {e}")
        return signals
    
    def get_plugin(self, signal_id: str) -> SignalPlugin:
        return self.plugins.get(signal_id)
    
    def get_signal_ids(self) -> List[str]:
        return list(self.plugins.keys())
    
    def get_stats(self) -> Dict[str, Any]:
        return {
            "total_plugins": len(self.plugins),
            "plugin_ids": list(self.plugins.keys()),
            "data_dir": self.data_dir,
            "load_static": self.load_static
        }
